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

# ... (Keep existing imports and config)

# ================= 功能 1: 仪表盘统计 (通用逻辑) =================
@app.get("/stats/dashboard")
def get_dashboard_stats(
    start_date: str = None, 
    end_date: str = None,
    manufacturer: str = None, # Comma separated for multi-select
    inspector_id: int = None,
    granularity: str = 'day' # 'day' or 'month'
):
    try:
        # 基础查询 (包含所有需要的字段)
        query_str = """
        SELECT 
            e.experiment_id, 
            e.experiment_time, 
            d.manufacturer, 
            d.model,
            e.inspector_id,
            i.name as inspector_name,
            er.pass_flag 
        FROM experiment e
        JOIN device d ON e.device_id = d.device_id
        JOIN inspector i ON e.inspector_id = i.inspector_id
        JOIN experiment_result er ON e.experiment_id = er.experiment_id
        WHERE 1=1
        """
        
        params = {}
        if start_date:
            query_str += " AND e.experiment_time >= :start_date"
            params['start_date'] = start_date
        if end_date:
            query_str += " AND e.experiment_time <= :end_date"
            params['end_date'] = end_date + " 23:59:59"
        
        if manufacturer:
            m_list = manufacturer.split(',')
            if len(m_list) == 1:
                query_str += " AND d.manufacturer = :manufacturer"
                params['manufacturer'] = m_list[0]
            else:
                 keys = [f"m{i}" for i in range(len(m_list))]
                 clause = ", ".join([f":{k}" for k in keys])
                 query_str += f" AND d.manufacturer IN ({clause})"
                 for k, v in zip(keys, m_list):
                     params[k] = v

        if inspector_id:
            query_str += " AND e.inspector_id = :inspector_id"
            params['inspector_id'] = inspector_id
            
        with engine.connect() as conn:
            df = pd.read_sql(text(query_str), conn, params=params)

        if df.empty:
            return {
                "total_inspections": 0,
                "pass_rate": 0,
                "manufacturer_pass_rate": {},
                "daily_trend": {},
                "monthly_workload": {},
                "summary_table": [],
                "inspector_workload": {},
                "model_fail_stats": {},
                "inspector_man_rate": {},
                "inspector_prod_rate": {}
            }
        
        df['experiment_time'] = pd.to_datetime(df['experiment_time'])
        
        # 1. Total Count & Pass Rate
        total_count = len(df)
        overall_pass_rate = 0
        if total_count > 0:
            overall_pass_rate = round((df['pass_flag'].sum() / total_count) * 100, 2)

        # 3. Manufacturer Pass Rate
        manufacturer_stats = df.groupby('manufacturer')['pass_flag'].mean().mul(100).round(2).to_dict()

        # 4. Trend (Dynamic Granularity)
        if not df.empty:
            if granularity == 'month':
                # Group by Month
                trend_data = df.groupby(pd.Grouper(key='experiment_time', freq='ME'))['experiment_id'].nunique()
                # Reindex to fill missing months
                idx = pd.date_range(trend_data.index.min(), trend_data.index.max(), freq='ME')
                trend_data = trend_data.reindex(idx, fill_value=0)
                daily_trend_formatted = {k.strftime('%Y-%m'): int(v) for k, v in trend_data.items()}
            else:
                # Group by Day (Default)
                trend_data = df.groupby(pd.Grouper(key='experiment_time', freq='D'))['experiment_id'].nunique()
                idx = pd.date_range(trend_data.index.min(), trend_data.index.max(), freq='D')
                trend_data = trend_data.reindex(idx, fill_value=0)
                daily_trend_formatted = {k.strftime('%Y-%m-%d'): int(v) for k, v in trend_data.items()}
        else:
            daily_trend_formatted = {}
        
        # 5. Monthly Workload (Always Monthly for this chart)
        monthly_workload = df.groupby(pd.Grouper(key='experiment_time', freq='ME'))['experiment_id'].nunique()
        monthly_workload_formatted = {k.strftime('%Y-%m'): int(v) for k, v in monthly_workload.items()}

        # 6. Summary Table
        summary_df = df.groupby('manufacturer').agg(
            total_count=('pass_flag', 'count'),
            pass_count=('pass_flag', 'sum')
        ).reset_index()
        summary_df['fail_count'] = summary_df['total_count'] - summary_df['pass_count']
        summary_df['pass_rate'] = (summary_df['pass_count'] / summary_df['total_count'] * 100).round(2)
        summary_table = summary_df.to_dict(orient='records')

        # 7. Inspector Workload
        inspector_workload = df.groupby('inspector_name')['experiment_id'].nunique().sort_values(ascending=False).head(10).to_dict()
        
        # 8. Failure Analysis
        model_fail_stats = {}
        fail_df = df[df['pass_flag'] == 0]
        if not fail_df.empty:
            model_fail_stats = fail_df.groupby('model').size().sort_values(ascending=False).head(5).to_dict()

        # 9. Inspector -> Manufacturer
        inspector_man_rate = df.groupby('manufacturer')['pass_flag'].mean().mul(100).round(2).to_dict()

        # 10. Inspector -> Product
        inspector_prod_rate = df.groupby('model')['pass_flag'].mean().mul(100).round(2).to_dict()

        # 11. Manufacturer Trend
        manufacturer_trend = {}
        if manufacturer:
             trend_df = df.groupby([pd.Grouper(key='experiment_time', freq='ME'), 'manufacturer'])['pass_flag'].mean().mul(100).round(2).unstack(fill_value=0)
             trend_df.index = trend_df.index.strftime('%Y-%m')
             manufacturer_trend = trend_df.to_dict()
        
        return {
            "total_inspections": int(total_count),
            "pass_rate": overall_pass_rate,
            "manufacturer_pass_rate": manufacturer_stats,
            "manufacturer_trend": manufacturer_trend,
            "daily_trend": daily_trend_formatted,
            "monthly_workload": monthly_workload_formatted,
            "summary_table": summary_table,
            "inspector_workload": inspector_workload,
            "model_fail_stats": model_fail_stats,
            "inspector_man_rate": inspector_man_rate,
            "inspector_prod_rate": inspector_prod_rate
        }
    except Exception as e:
        print("❌ 统计接口报错:")
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"message": str(e)})

# ================= 独立接口 =================

@app.get("/stats/trend")
def get_trend_stats(start_date: str = None, end_date: str = None, granularity: str = 'day'):
    res = get_dashboard_stats(start_date=start_date, end_date=end_date, granularity=granularity)
    return res["daily_trend"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/inspector")
def get_inspector_stats(start_date: str = None, end_date: str = None):
    # Only time filter affects ranking
    res = get_dashboard_stats(start_date=start_date, end_date=end_date)
    return res["inspector_workload"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/failure")
def get_failure_stats(manufacturer: str = None):
    # Multi-select manufacturer supported
    res = get_dashboard_stats(manufacturer=manufacturer)
    return res["model_fail_stats"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/manufacturer")
def get_manufacturer_stats(manufacturer: str = None, start_date: str = None, end_date: str = None):
    # Multi-select manufacturer + Date range
    res = get_dashboard_stats(manufacturer=manufacturer, start_date=start_date, end_date=end_date)
    # If manufacturer is selected, return trend data, otherwise return bar chart data
    if manufacturer:
         return res["manufacturer_trend"] if not isinstance(res, JSONResponse) else res
    return res["manufacturer_pass_rate"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/workload")
def get_workload_stats(inspector_id: int = None):
    # Filter by specific inspector
    res = get_dashboard_stats(inspector_id=inspector_id)
    return res["monthly_workload"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/inspector_manufacturer")
def get_inspector_manufacturer_stats(inspector_id: int = None):
    # Specific inspector -> Manufacturer Rate
    res = get_dashboard_stats(inspector_id=inspector_id)
    return res["inspector_man_rate"] if not isinstance(res, JSONResponse) else res

@app.get("/stats/inspector_product")
def get_inspector_product_stats(inspector_id: int = None):
    # Specific inspector -> Product Rate
    res = get_dashboard_stats(inspector_id=inspector_id)
    return res["inspector_prod_rate"] if not isinstance(res, JSONResponse) else res

# ================= 功能 2: PDF 报告生成 (适配 5 表结构) =================
@app.get("/report/download/{experiment_id}")
def generate_pdf_report(experiment_id: int):
    try:
        # 1. 查基本信息 (关联 experiment, device, inspector)
        sql_exp = text(f"""
        SELECT e.experiment_time, d.name as device_name, d.model, i.name as inspector_name,
               d.manufacturer, d.origin, d.production_date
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
        c.drawString(50, y, f"生产厂商: {info['manufacturer']}")
        c.drawString(300, y, f"产地: {info['origin']}")
        y -= 25
        c.drawString(50, y, f"出厂日期: {str(info['production_date']).split()[0]}")
        c.drawString(300, y, f"检测人员: {info['inspector_name']}")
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
            if row['pass_flag'] == 1:
                c.setFillColorRGB(0, 0.5, 0) # 绿色
            else:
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