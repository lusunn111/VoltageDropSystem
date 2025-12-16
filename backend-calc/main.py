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
# 1. 请确认端口号是 3306 还是 Docker 映射出来的其他端口 (比如 3307?)
# 2. 如果连不上，尝试把 localhost 改成 127.0.0.1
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
    return {"message": "Python Service Running (Schema Fixed)", "status": "OK"}

# ================= 功能 1: 仪表盘统计 (完全适配 snake_case) =================
@app.get("/stats/dashboard")
def get_dashboard_stats():
    try:
        # ⚠️ 修正：表名单数小写，列名下划线小写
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

        # 数据清洗 (注意 Pandas 列名现在全是小写了)
        df['experiment_time'] = pd.to_datetime(df['experiment_time'])
        
        # 统计 A: 本月检测总量
        current_month = datetime.now().strftime('%Y-%m')
        monthly_count = len(df[df['experiment_time'].dt.strftime('%Y-%m') == current_month])

        # 统计 B: 各厂商合格率
        # pass_flag: 1=合格, 0=不合格
        manufacturer_stats = df.groupby('manufacturer')['pass_flag'].mean().mul(100).round(2).to_dict()

        # 统计 C: 每日检测趋势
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

@app.get("/report/download/{experiment_id}")
def generate_pdf_report(experiment_id: int):
    try:
        # 1. 查数据 (SQL 不变)
        sql_exp = text(f"""
        SELECT e.experiment_time, d.name as device_name, d.model, i.name as inspector_name
        FROM experiment e
        JOIN device d ON e.device_id = d.device_id
        JOIN inspector i ON e.inspector_id = i.inspector_id
        WHERE e.experiment_id = :eid
        """)
        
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

        # 2. 准备画布
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        
        # =============== 🛠️ 核心修复开始：注册中文字体 ===============
        # 我们尝试注册 Windows 自带的 "黑体" (SimHei)，这个对 PDF 支持最稳定
        # 字体路径通常是 C:/Windows/Fonts/simhei.ttf
        
        font_name = "Helvetica" # 默认后备
        try:
            # 注册字体：给它起名叫 "MyChineseFont"
            # 注意：路径中的斜杠要用 / 或者 \\
            pdfmetrics.registerFont(TTFont('MyChineseFont', 'C:/Windows/Fonts/simhei.ttf'))
            font_name = "MyChineseFont" # 注册成功，切换字体变量
        except Exception as font_err:
            print(f"⚠️ 字体加载失败，将无法显示中文: {font_err}")
            # 如果黑体找不到，你可以试试微软雅黑: 'C:/Windows/Fonts/msyh.ttc'
        
        # =============== 🛠️ 核心修复结束 ===============

        # 3. 使用新注册的中文字体
        c.setFont(font_name, 20)
        c.drawString(200, 800, f"Detection Report #{experiment_id}") # 标题
        
        c.setFont(font_name, 12) # 切回小字号，也要用中文字体
        y = 750
        
        # 这里的字段包含中文，必须用支持中文的 font_name
        c.drawString(50, y, f"设备名称: {info['device_name']} ({info['model']})")
        y -= 20
        c.drawString(50, y, f"检测人员: {info['inspector_name']}")
        y -= 20
        c.drawString(50, y, f"检测时间: {str(info['experiment_time'])}")
        
        # 表头 (英文改中文也可以了)
        y -= 50
        c.line(50, y+15, 500, y+15)
        c.drawString(50, y, "档位 (Gear)")
        c.drawString(150, y, "百分比")
        c.drawString(250, y, "二次电压 (V)")
        c.drawString(400, y, "结果")
        c.line(50, y-5, 500, y-5)

        # 内容
        y -= 25
        for _, row in df_res.iterrows():
            c.drawString(50, y, str(row['gear']))
            c.drawString(150, y, str(row['percent']) + "%")
            c.drawString(250, y, str(row['secondary_voltage']))
            
            # 结果判定
            res_str = "合格" if row['pass_flag'] == 1 else "不合格"
            if row['pass_flag'] == 0:
                c.setFillColorRGB(1, 0, 0) # 红色
            c.drawString(400, y, res_str)
            c.setFillColorRGB(0, 0, 0) # 恢复黑色
            y -= 20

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
# ================= 功能 3: 批量导入 (完全适配 snake_case) =================
@app.post("/import/results")
async def import_results(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        elif file.filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(contents))
        else:
            return JSONResponse(status_code=400, content={"message": "只支持 CSV 或 Excel"})

        # 映射表：CSV中文表头 -> 数据库实际字段名 (全小写下划线)
        column_mapping = {
            "实验ID": "experiment_id",
            "测试项目ID": "item_id",
            "电压值": "secondary_voltage", 
            "是否合格": "pass_flag"
        }
        
        # 检查列
        if not all(col in df.columns for col in column_mapping.keys()):
             return JSONResponse(status_code=400, content={"message": "缺少必要列，请检查模板"})

        df = df.rename(columns=column_mapping)
        
        # 筛选出有效的列
        df_final = df[list(column_mapping.values())]
        
        # 写入数据库
        # ⚠️ 修正：表名为 experiment_result (单数下划线)
        with engine.begin() as connection:
            df_final.to_sql('experiment_result', con=connection, if_exists='append', index=False)

        return {"message": f"成功导入 {len(df_final)} 条数据！"}

    except Exception as e:
        print("❌ 导入报错:")
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"message": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)