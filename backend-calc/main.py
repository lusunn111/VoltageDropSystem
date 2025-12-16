from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sqlalchemy import create_engine, text
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import io
import traceback
from datetime import datetime

# ================= 配置区域 =================
# 请确保端口号与 appsettings.json 一致
DB_URL = "mysql+pymysql://root:151811@127.0.0.1:3306/appdb"

app = FastAPI(title="Voltage Drop Calculation Service")

# 允许 Vue 跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = create_engine(DB_URL)

# ================= 功能 0: 根路由 =================
@app.get("/")
def read_root():
    return {"message": "Python Service Running (Final Version)", "status": "OK"}

# ================= 功能 1: 仪表盘统计 (适配 5 表结构) =================
@app.get("/stats/dashboard")
def get_dashboard_stats():
    try:
        # SQL 修正：完全匹配 snake_case 表名和字段名
        query = """
        SELECT 
            e.experiment_id, 
            e.experiment_time, 
            d.manufacturer, 
            er.pass_flag 
        FROM experiment e
        JOIN device d ON e.device_id = d.device_id
        JOIN experiment_result er ON e.experiment_id = er.experiment_id
        """
        
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)

        if df.empty:
            return {
                "total_inspections_this_month": 0,
                "manufacturer_pass_rate": {},
                "daily_trend": {}
            }

        # 数据清洗
        df['experiment_time'] = pd.to_datetime(df['experiment_time'])
        
        # 统计 A: 本月检测总量
        current_month = datetime.now().strftime('%Y-%m')
        monthly_count = len(df[df['experiment_time'].dt.strftime('%Y-%m') == current_month])

        # 统计 B: 各厂商合格率 (pass_flag 1=合格, 0=不合格)
        manufacturer_stats = df.groupby('manufacturer')['pass_flag'].mean().mul(100).round(2).to_dict()

        # 统计 C: 每日检测趋势 (最近7天)
        daily_trend = df.set_index('experiment_time').resample('D').size().tail(7).to_dict()
        daily_trend_formatted = {k.strftime('%m-%d'): v for k, v in daily_trend.items()}

        return {
            "total_inspections_this_month": monthly_count,
            "manufacturer_pass_rate": manufacturer_stats,
            "daily_trend": daily_trend_formatted
        }

    except Exception as e:
        print("❌ 统计接口报错:")
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"message": str(e)})

# ================= 功能 2: PDF 报告生成 (适配 5 表结构) =================
@app.get("/report/download/{experiment_id}")
def generate_pdf_report(experiment_id: int):
    try:
        # 1. 查基本信息 (关联 experiment, device, inspector)
        sql_exp = text(f"""
        SELECT e.experiment_time, d.name as device_name, d.model, i.name as inspector_name
        FROM experiment e
        JOIN device d ON e.device_id = d.device_id
        JOIN inspector i ON e.inspector_id = i.inspector_id
        WHERE e.experiment_id = :eid
        """)
        
        # 2. 查结果详情 (关联 experiment_result, test_item)
        sql_res = text(f"""
        SELECT t.gear, t.percent, er.secondary_voltage, er.pass_flag
        FROM experiment_result er
        JOIN test_item t ON er.item_id = t.item_id
        WHERE er.experiment_id = :eid
        """)
        
        with engine.connect() as conn:
            df_exp = pd.read_sql(sql_exp, conn, params={"eid": experiment_id})
            df_res = pd.read_sql(sql_res, conn, params={"eid": experiment_id})

        if df_exp.empty:
            raise HTTPException(status_code=404, detail="Experiment not found")
        
        info = df_exp.iloc[0]

        # 3. 生成 PDF
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        
        # 注册中文字体 (防止中文乱码，推荐使用 SimHei)
        font_name = "Helvetica" 
        try:
            pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
            font_name = "SimHei"
        except:
            print("⚠️ 未找到 SimHei 字体，中文可能显示为方框")
            pass

        # 标题
        c.setFont(font_name, 20)
        c.drawString(200, 800, f"检测报告 (Report #{experiment_id})")
        
        # 基础信息
        c.setFont(font_name, 12)
        y = 750
        c.drawString(50, y, f"设备名称: {info['device_name']} ({info['model']})")
        y -= 25
        c.drawString(50, y, f"检测人员: {info['inspector_name']}")
        y -= 25
        c.drawString(50, y, f"检测时间: {str(info['experiment_time'])}")
        
        # 表格头
        y -= 50
        c.line(50, y+15, 500, y+15)
        c.drawString(50, y, "档位")
        c.drawString(150, y, "百分比")
        c.drawString(250, y, "二次电压 (V)")
        c.drawString(400, y, "结果")
        c.line(50, y-5, 500, y-5)

        # 表格内容
        y -= 25
        for _, row in df_res.iterrows():
            c.drawString(50, y, str(row['gear']))
            c.drawString(150, y, str(row['percent']) + "%")
            c.drawString(250, y, str(row['secondary_voltage']))
            
            res_str = "合格" if row['pass_flag'] == 1 else "不合格"
            if row['pass_flag'] == 0:
                c.setFillColorRGB(1, 0, 0) # 红色
            c.drawString(400, y, res_str)
            c.setFillColorRGB(0, 0, 0) # 恢复黑色
            y -= 25

        c.save()
        buffer.seek(0)
        
        return StreamingResponse(
            buffer, 
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=report_{experiment_id}.pdf"}
        )

    except Exception as e:
        print("❌ PDF 生成报错:")
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"message": str(e)})

# ================= 功能 3: 智能批量导入 (四合一) =================
@app.post("/import/data")
async def import_data(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        elif file.filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            return JSONResponse(status_code=400, content={"message": "只支持 CSV 或 Excel"})

        # 清除表头空格
        df.columns = df.columns.str.strip()
        columns = set(df.columns)

        # 定义映射规则 (支持中文表头 -> 数据库字段 OR 英文表头直接入库)
        
        # 1. Device (设备表)
        if {"设备编号", "设备名称"}.issubset(columns) or {"device_id", "name"}.issubset(columns):
            table_name = "device"
            # 优先匹配中文，如果用户传的是英文表头，rename 也没关系
            mapping = {
                "设备编号": "device_id", "设备名称": "name", "型号": "model", 
                "生产厂商": "manufacturer", "产地": "origin", 
                "出厂日期": "production_date", "送检日期": "submit_date"
            }
            # 处理日期
            for date_col in ["production_date", "submit_date", "出厂日期", "送检日期"]:
                if date_col in df.columns:
                    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')

        # 2. TestItem (测试项目表)
        elif {"档位", "百分比", "上限"}.issubset(columns) or {"gear", "percent", "upper_limit"}.issubset(columns):
            table_name = "test_item"
            mapping = {
                "项目ID": "item_id", "档位": "gear", "百分比": "percent",
                "下限": "lower_limit", "上限": "upper_limit", "标准值": "measured_value"
            }

        # 3. Experiment (实验记录表)
        elif {"实验ID", "设备编号", "检测员ID"}.issubset(columns) or {"experiment_id", "device_id", "inspector_id"}.issubset(columns):
            table_name = "experiment"
            mapping = {
                "实验ID": "experiment_id", "设备编号": "device_id", 
                "检测员ID": "inspector_id", "检测时间": "experiment_time"
            }
            if "检测时间" in df.columns: df["检测时间"] = pd.to_datetime(df["检测时间"], errors='coerce')
            if "experiment_time" in df.columns: df["experiment_time"] = pd.to_datetime(df["experiment_time"], errors='coerce')

        # 4. ExperimentResult (实验结果表)
        elif {"实验ID", "测试项目ID", "电压值"}.issubset(columns) or {"experiment_id", "item_id", "secondary_voltage"}.issubset(columns):
            table_name = "experiment_result"
            mapping = {
                "实验ID": "experiment_id", "测试项目ID": "item_id",
                "电压值": "secondary_voltage", "是否合格": "pass_flag", "检测时间": "detected_time"
            }

        else:
            return JSONResponse(status_code=400, content={"message": "无法识别表格类型，请检查表头"})

        # 执行列名映射
        df = df.rename(columns=mapping)
        
        # 写入数据库
        # 注意：这里我们只取数据库里有的列，防止多余列报错
        # (简单起见，这里直接全量写入，依靠 SQL 报错来反馈问题)
        with engine.begin() as connection:
            df.to_sql(table_name, con=connection, if_exists='append', index=False)

        return {"message": f"成功导入 {table_name} 表，共 {len(df)} 条数据！"}

    except Exception as e:
        print("❌ 导入报错:")
        traceback.print_exc()
        msg = str(e)
        if "Duplicate entry" in msg:
            msg = "导入失败：主键重复 (ID冲突)"
        elif "foreign key constraint" in msg:
            msg = "导入失败：关联数据缺失 (例如导入实验时设备ID不存在)"
        return JSONResponse(status_code=500, content={"message": msg})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)