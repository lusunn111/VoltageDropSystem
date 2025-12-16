import pymysql
import random
from datetime import datetime, timedelta
from faker import Faker

# ================= 配置区域 =================
DB_HOST = '127.0.0.1'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '151811'  # 你的密码
DB_NAME = 'appdb'

# 初始化 Faker
fake = Faker('zh_CN')

# 数据量配置
NUM_DEVICES = 15      # 不超过15台
NUM_INSPECTORS = 10   # 不超过10人
NUM_EXPERIMENTS = 100 # 100次实验 * 4个项目 = 400条结果
PASS_RATE = 0.8       # 80%合格率

# 固定实验项目配置 (项目名, 档位, 百分比, 下限, 上限, 标称值/参考值)
FIXED_ITEMS = [
    ("PT1", "100V", 20.0, 19.6, 20.4, 20.0),
    ("PT2", "100V", 100.0, 98.0, 102.0, 100.0),
    ("CT1", "5A", 5.0, 4.90, 5.10, 4.99),
    ("CT2", "5A", 100.0, 98.0, 102.0, 99.0),
]
# ===========================================

def get_connection(db_name=None):
    """获取数据库连接"""
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=db_name,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def init_database():
    """初始化数据库（删库建库）"""
    print(f"🔌 正在连接 MySQL ({DB_HOST})...")
    # 先连接系统库来创建数据库
    conn = get_connection() 
    try:
        with conn.cursor() as cursor:
            print(f"🗑️  正在重置数据库 {DB_NAME}...")
            cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
            cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✅ 数据库 {DB_NAME} 创建成功")
    finally:
        conn.close()

def init_tables():
    """创建所有表结构"""
    conn = get_connection(DB_NAME)
    try:
        with conn.cursor() as cursor:
            print("🏗️  正在创建表结构...")
            
            # 1. Device 表
            cursor.execute("""
            CREATE TABLE device (
                device_id VARCHAR(32) NOT NULL COMMENT 'Device identifier',
                name VARCHAR(100) NOT NULL COMMENT 'Device name',
                model VARCHAR(100) DEFAULT NULL COMMENT 'Device model',
                origin VARCHAR(100) DEFAULT NULL COMMENT 'Place of origin',
                manufacturer VARCHAR(100) DEFAULT NULL COMMENT 'Manufacturer',
                submit_date DATE DEFAULT NULL COMMENT 'Submission date',
                production_date DATE DEFAULT NULL COMMENT 'Production date',
                PRIMARY KEY (device_id),
                KEY idx_manufacturer (manufacturer),
                KEY idx_submit_date (submit_date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)

            # 2. TestItem 表
            cursor.execute("""
            CREATE TABLE test_item (
                item_id BIGINT AUTO_INCREMENT NOT NULL COMMENT 'Item identifier',
                gear VARCHAR(20) NOT NULL COMMENT 'Gear / range',
                percent DECIMAL(6,2) NOT NULL COMMENT 'Percentage setting',
                lower_limit DECIMAL(12,6) NOT NULL COMMENT 'Lower bound',
                upper_limit DECIMAL(12,6) NOT NULL COMMENT 'Upper bound',
                measured_value DECIMAL(12,6) DEFAULT NULL COMMENT 'Standard/Ref Value',
                PRIMARY KEY (item_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)

            # 3. Inspector 表
            cursor.execute("""
            CREATE TABLE inspector (
                inspector_id BIGINT AUTO_INCREMENT NOT NULL COMMENT 'Inspector identifier',
                name VARCHAR(50) NOT NULL COMMENT 'Inspector name',
                phone VARCHAR(20) DEFAULT NULL COMMENT 'Phone number',
                PRIMARY KEY (inspector_id),
                KEY idx_name (name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)

            # 4. Experiment 表
            cursor.execute("""
            CREATE TABLE experiment (
                experiment_id BIGINT AUTO_INCREMENT NOT NULL COMMENT 'Experiment identifier',
                inspector_id BIGINT NOT NULL COMMENT 'Inspector reference',
                device_id VARCHAR(32) NOT NULL COMMENT 'Device reference',
                experiment_time DATETIME NOT NULL COMMENT 'Experiment time',
                PRIMARY KEY (experiment_id),
                KEY idx_inspector (inspector_id),
                KEY idx_device (device_id),
                KEY idx_time (experiment_time),
                CONSTRAINT fk_exp_inspector FOREIGN KEY (inspector_id) REFERENCES inspector (inspector_id),
                CONSTRAINT fk_exp_device FOREIGN KEY (device_id) REFERENCES device (device_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)

            # 5. ExperimentResult 表
            cursor.execute("""
            CREATE TABLE experiment_result (
                result_id BIGINT AUTO_INCREMENT NOT NULL COMMENT 'Result identifier',
                experiment_id BIGINT NOT NULL COMMENT 'Experiment reference',
                item_id BIGINT NOT NULL COMMENT 'Test item reference',
                secondary_voltage DECIMAL(10,4) DEFAULT NULL COMMENT 'Secondary voltage',
                detected_time DATETIME DEFAULT NULL COMMENT 'Detection time',
                pass_flag TINYINT(1) DEFAULT NULL COMMENT '1=pass, 0=fail',
                PRIMARY KEY (result_id),
                KEY idx_exp (experiment_id),
                KEY idx_item (item_id),
                KEY idx_pass (pass_flag),
                CONSTRAINT fk_res_exp FOREIGN KEY (experiment_id) REFERENCES experiment (experiment_id),
                CONSTRAINT fk_res_item FOREIGN KEY (item_id) REFERENCES test_item (item_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            print("✅ 表结构创建完毕")
    finally:
        conn.close()

def generate_data():
    """生成并插入模拟数据"""
    conn = get_connection(DB_NAME)
    try:
        with conn.cursor() as cursor:
            print("🎲 正在生成模拟数据...")

            # --- 1. 插入检测员 (Inspectors) ---
            inspector_ids = []
            for _ in range(NUM_INSPECTORS):
                name = fake.name()
                phone = fake.phone_number()
                cursor.execute(
                    "INSERT INTO inspector (name, phone) VALUES (%s, %s)",
                    (name, phone)
                )
                inspector_ids.append(cursor.lastrowid)
            print(f"   -> 插入 {len(inspector_ids)} 名检测员")

            # --- 2. 插入设备 (Devices) ---
            device_ids = []
            for i in range(NUM_DEVICES):
                d_id = f"DEV{2023000+i}"
                name = random.choice(["互感器二次压降检测仪", "手持式压降测试仪", "无线二次压降测试系统"])
                model = f"YJ-{random.randint(100, 999)}{random.choice(['A', 'B', 'Pro'])}"
                origin = fake.city()
                manufacturer = fake.company()
                
                # 时间逻辑：最近2个月
                end_date = datetime.now()
                start_date = end_date - timedelta(days=60)
                random_days = random.randrange((end_date - start_date).days)
                submit_date = (start_date + timedelta(days=random_days)).date()
                production_date = submit_date - timedelta(days=random.randint(30, 365))

                cursor.execute(
                    "INSERT INTO device (device_id, name, model, origin, manufacturer, submit_date, production_date) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (d_id, name, model, origin, manufacturer, submit_date, production_date)
                )
                device_ids.append(d_id)
            print(f"   -> 插入 {len(device_ids)} 台设备")

            # --- 3. 插入实验项目 (TestItems) ---
            item_db_ids = [] # 存储数据库生成的ID
            for item in FIXED_ITEMS:
                # gear, percent, lower, upper, measured(nominal)
                cursor.execute(
                    "INSERT INTO test_item (gear, percent, lower_limit, upper_limit, measured_value) VALUES (%s, %s, %s, %s, %s)",
                    (item[1], item[2], item[3], item[4], item[5])
                )
                item_db_ids.append(cursor.lastrowid)
            print(f"   -> 插入 {len(item_db_ids)} 个标准实验项目")

            # --- 4. 插入实验 (Experiments) 和 结果 (Results) ---
            result_count = 0
            for _ in range(NUM_EXPERIMENTS):
                # 随机实验信息
                ins_id = random.choice(inspector_ids)
                dev_id = random.choice(device_ids)
                
                # 随机实验时间（最近2个月）
                end_time = datetime.now()
                start_time = end_time - timedelta(days=60)
                exp_seconds = random.randint(0, int((end_time - start_time).total_seconds()))
                exp_time = start_time + timedelta(seconds=exp_seconds)

                # 插入实验记录
                cursor.execute(
                    "INSERT INTO experiment (inspector_id, device_id, experiment_time) VALUES (%s, %s, %s)",
                    (ins_id, dev_id, exp_time)
                )
                exp_id = cursor.lastrowid

                # 为该实验插入4条结果（对应4个固定项目）
                for idx, item_id in enumerate(item_db_ids):
                    config = FIXED_ITEMS[idx] # 获取该项目的配置限制
                    lower = config[3]
                    upper = config[4]

                    # 判定合格
                    is_pass = 1 if random.random() < PASS_RATE else 0
                    
                    if is_pass:
                        val = random.uniform(lower, upper)
                    else:
                        # 随机偏大或偏小
                        if random.random() < 0.5:
                            val = lower - random.uniform(0.01, 0.5)
                        else:
                            val = upper + random.uniform(0.01, 0.5)
                    
                    # 检测时间比实验时间稍晚
                    det_time = exp_time + timedelta(minutes=random.randint(1, 20))

                    cursor.execute(
                        "INSERT INTO experiment_result (experiment_id, item_id, secondary_voltage, detected_time, pass_flag) VALUES (%s, %s, %s, %s, %s)",
                        (exp_id, item_id, val, det_time, is_pass)
                    )
                    result_count += 1
            
            print(f"   -> 插入 {NUM_EXPERIMENTS} 条实验记录，共 {result_count} 条详细测试结果")
        
        conn.commit()
        print("💾 数据提交完成！")

    finally:
        conn.close()

if __name__ == "__main__":
    try:
        init_database()
        init_tables()
        generate_data()
        print("\n🎉 全部搞定！数据库 appdb 已准备就绪。")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")