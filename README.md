```bash
docker run -d --name mysql8   -p 3306:3306   -e MYSQL_ROOT_PASSWORD=151811   -e MYSQL_DATABASE=appdb   -v mysql8_data:/var/lib/mysql   --restart unless-stopped   mysql:8.4

root 151811 3306   MySQL Community Server - GPL
```

# 二次压降检测仪检定信息管理系统的设计与实现

## 软件工程课程设计考核要求

题目名称：二次压降检测仪检定信息管理系统的设计与实现

项目目标：开发一套二次压降检测仪信息管理软件系统，实现如下功能：

1. 灵活的数据输入管理
   - [x] 手动输入被检测设备信息、实验信息与结果数据 - asp.net
   - [ ] 支持批量导入(如 CSV/Excel) - Python
2. 实验数据采集与管理
   - [x] 将实验数据统一存储在数据库中
   - [x] 支持数据的查询 - asp.net
   - [x] 修改 - asp.net
   - [x] 删除 - asp.net
   - [x] CRUD - asp.net
3. 查询统计功能
   - [ ] 根据实验数据生成统计结果(按时间段，统计检测数量；根据厂商统计合格率等) - Python
   - [ ] 支持按月统计检测工作量等; - Python
   - [ ] 支持联表查询; - Python
4. 报告生成与打印：
   - [ ] 根据实验结果自动生成检测报告 - Python
   - [ ] 支持 PDF 导出和打印 - Python

技术栈（前端框架、后端框架、数据库、报告生成方式）由学生自行选择，并在报告中说明理由。

## 技术栈

前端与后端简单CURD部分:`Blazor`

后端复杂查询逻辑以及复杂功能部分:`python flask`

接口均遵循REST接口设计。

## 数据库设计

设备(<u>设备编号</u>,名称,型号,产地,制造商,送检日期,生产日期)

实验项目(<u>项目编号</u>,档位,百分比,数据下限,数据上限,实测数据)

检测员(<u>编号</u>,姓名,电话)

实验(<u>实验编号</u>,**检测员编号**,**设备编号**,实验时间)

实验结果(<u>结果编号</u>,**实验编号**,**项目编号,** 二次电压, 检测时间,合格否)

Device(**device_id**, name, model, origin, manufacturer, submit_date, production_date)

TestItem(**item_id**, gear, percent, lower_limit, upper_limit, measured_value)

Inspector(**inspector_id**, name, phone)

Experiment(**experiment_id**, inspector_id, device_id, experiment_time)

ExperimentResult(**result_id**, experiment_id, item_id, secondary_voltage, detected_time, pass_flag)

### 1) device

Entity: `Device(DeviceID, Name, Model, Origin, Manufacturer, SubmitDate, ProductionDate)`

| Column          | Type (MySQL 8.x) | PK   | FK   | NULL | Notes             | Index   |
| --------------- | ---------------- | ---- | ---- | ---- | ----------------- | ------- |
| device_id       | VARCHAR(32)      | YES  |      | NO   | Device identifier | PRIMARY |
| name            | VARCHAR(100)     |      |      | NO   | Device name       |         |
| model           | VARCHAR(100)     |      |      | YES  | Device model      |         |
| origin          | VARCHAR(100)     |      |      | YES  | Place of origin   |         |
| manufacturer    | VARCHAR(100)     |      |      | YES  | Manufacturer      | INDEX   |
| submit_date     | DATE             |      |      | YES  | Submission date   | INDEX   |
| production_date | DATE             |      |      | YES  | Production date   |         |

------

### 2) test_item

Entity: `TestItem(ItemID, Gear, Percent, LowerLimit, UpperLimit, MeasuredValue)`

| Column         | Type (MySQL 8.x)      | PK   | FK   | NULL | Notes              | Index   |
| -------------- | --------------------- | ---- | ---- | ---- | ------------------ | ------- |
| item_id        | BIGINT AUTO_INCREMENT | YES  |      | NO   | Item identifier    | PRIMARY |
| gear           | VARCHAR(20)           |      |      | NO   | Gear / range       |         |
| percent        | DECIMAL(6,2)          |      |      | NO   | Percentage setting |         |
| lower_limit    | DECIMAL(12,6)         |      |      | NO   | Lower bound        |         |
| upper_limit    | DECIMAL(12,6)         |      |      | NO   | Upper bound        |         |
| measured_value | DECIMAL(12,6)         |      |      | YES  | Measured value     |         |

------

### 3) inspector

Entity: `Inspector(InspectorID, Name, Phone)`

| Column       | Type (MySQL 8.x)      | PK   | FK   | NULL | Notes                | Index   |
| ------------ | --------------------- | ---- | ---- | ---- | -------------------- | ------- |
| inspector_id | BIGINT AUTO_INCREMENT | YES  |      | NO   | Inspector identifier | PRIMARY |
| name         | VARCHAR(50)           |      |      | NO   | Inspector name       | INDEX   |
| phone        | VARCHAR(20)           |      |      | YES  | Phone number         |         |

------

### 4) experiment

Entity: `Experiment(ExperimentID, InspectorID, DeviceID, ExperimentTime)`

| Column          | Type (MySQL 8.x)      | PK   | FK                            | NULL | Notes                 | Index   |
| --------------- | --------------------- | ---- | ----------------------------- | ---- | --------------------- | ------- |
| experiment_id   | BIGINT AUTO_INCREMENT | YES  |                               | NO   | Experiment identifier | PRIMARY |
| inspector_id    | BIGINT                |      | YES → inspector(inspector_id) | NO   | Inspector reference   | INDEX   |
| device_id       | VARCHAR(32)           |      | YES → device(device_id)       | NO   | Device reference      | INDEX   |
| experiment_time | DATETIME              |      |                               | NO   | Experiment time       | INDEX   |

------

### 5) experiment_result

Entity: `ExperimentResult(ResultID, ExperimentID, ItemID, SecondaryVoltage, DetectedTime, PassFlag)`

| Column            | Type (MySQL 8.x)      | PK   | FK                              | NULL | Notes                | Index   |
| ----------------- | --------------------- | ---- | ------------------------------- | ---- | -------------------- | ------- |
| result_id         | BIGINT AUTO_INCREMENT | YES  |                                 | NO   | Result identifier    | PRIMARY |
| experiment_id     | BIGINT                |      | YES → experiment(experiment_id) | NO   | Experiment reference | INDEX   |
| item_id           | BIGINT                |      | YES → test_item(item_id)        | NO   | Test item reference  | INDEX   |
| secondary_voltage | DECIMAL(10,4)         |      |                                 | YES  | Secondary voltage    |         |
| detected_time     | DATETIME              |      |                                 | YES  | Detection time       | INDEX   |
| pass_flag         | TINYINT(1)            |      |                                 | YES  | 1=pass, 0=fail       | INDEX   |



| 模块         | 功能描述                                 |
| ------------ | ---------------------------------------- |
| 数据输入模块 | 手动输入实验数据、批量导入 Excel/CSV     |
| 数据管理模块 | 数据库存储、增删改查操作                 |
| 查统计模块   | 按条件联表查询数据，生成统计表格和图表   |
| 报告生成模块 | 根据数据生成检测报告，支持打印和导出 PDF |

```bash
python make_data.py --host 127.0.0.1 --port 3306 --user root --password 151811 --database appdb --inspectors 5 --devices 20 --experiments 200   --start 2023-10-01 --end 2023-10-31   --pass-rate 0.85 --reset

```





# 实现记录

你的环境配置**非常完美**，甚至可以说有些“超前”（.NET 9/10 和 Node v22 都是非常新的版本）。这意味着你完全具备开发**企业级前后端分离 + 微服务混合架构**的所有条件。

针对你的课程设计题目《二次压降检测仪检定信息管理系统》，结合你现有的技术栈（Vue + .NET + Python），我为你设计了一套既能拿高分（架构清晰、技术先进），又方便落地实现的架构方案。

------

## 1. 系统物理架构设计 (Project Structure)

为了让项目结构清晰，建议你在硬盘上创建一个总文件夹（例如 `VoltageDropSystem`），然后建立三个独立的子文件夹。这种结构在写报告时可以称为“**多语言微服务架构**”。

Plaintext

```
VoltageDropSystem/  (根目录)
├── frontend-web/    (Vue 3 前端项目)
│   ├── 负责：界面展示、用户交互、数据可视化(ECharts)
│   └── 运行端口：localhost:5173
│
├── backend-core/    (ASP.NET Core WebAPI 项目)
│   ├── 负责：核心业务、数据库读写(CRUD)、权限认证、调度Python服务
│   └── 运行端口：localhost:5000
│
└── backend-calc/    (Python FastAPI/Flask 项目)
    ├── 负责：复杂统计分析(Pandas)、生成PDF报告(ReportLab)
    └── 运行端口：localhost:8000
```

## 2. 数据交互流程设计 (Interaction Design)

这是架构设计的核心，你需要理解数据是如何在 Vue、.NET、Python 和 MySQL 之间流转的。

#### 场景一：日常操作（如：录入设备、查询设备列表）

- **路径**：Vue <--> .NET <--> MySQL
- **设计理由**：.NET (C#) 处理高并发和数据库读写（ORM）的性能和安全性优于 Python，且强类型语言不仅不容易出错，写 CRUD 代码也非常快（利用脚手架）。
- **流程**：
  1. 用户在 Vue 界面点击“查询”。
  2. Vue 发送请求 `GET /api/device` 给 .NET。
  3. .NET 通过 Entity Framework Core 查询 MySQL。
  4. 数据原路返回。

#### 场景二：核心计算（如：生成月度统计报表、导出 PDF）

- **路径**：Vue <--> .NET <--> Python <--> MySQL
- **设计理由**：课程要求 1 明确指出统计和报告生成推荐使用 Python。Python 在数据分析（Pandas）和 PDF 生成库方面比 .NET 更丰富简单。
- **流程**：
  1. 用户在 Vue 界面点击“生成月度报告”。
  2. Vue 发送请求 `POST /api/report/generate` 给 .NET（带着 Token 做权限验证）。
  3. .NET 验证通过后，作为“客户端”发起 HTTP 请求给 Python 服务（例如 `POST http://localhost:8000/create_pdf`）。
  4. Python 连接数据库读取数据，生成 PDF，返回文件路径或文件流给 .NET。
  5. .NET 将文件流转交给 Vue 进行下载。

------

### 3. 快速初始化代码

既然环境都好了，现在立刻打开终端（PowerShell），分别进入三个文件夹初始化项目骨架。

#### 第一步：初始化前端 (Vue 3)

```bash
# 1. 创建前端项目
npm create vue@latest frontend-web
# (交互提示中：TypeScript选No(如果不想折腾), Vue Router选Yes, Pinia选Yes, 其他No)

# 2. 进入目录并安装依赖
cd frontend-web
npm install
npm install axios element-plus  # 安装两个核心库：axios用于通信，element-plus用于UI组件
npm run dev #验证初始化成功
```

#### 第二步：初始化主后端 (.NET Core WebAPI)

```bash
# 1. 回到根目录，创建 .NET WebAPI 项目
cd ..
dotnet new webapi -n backend-core

# 2. 进入目录并添加数据库依赖包
cd backend-core
# 安装 Entity Framework Core 和 MySQL 驱动
dotnet add package Microsoft.EntityFrameworkCore
dotnet add package Pomelo.EntityFrameworkCore.MySql 
```

#### 第三步：初始化计算服务 (Python)

```bash
# 1. 回到根目录，创建 Python 文件夹
cd ..
mkdir backend-calc
cd backend-calc

# 2. 创建虚拟环境 (推荐)
conda create -n softwork python=3.10
conda activate softwork

# 3. 安装依赖框架
pip install fastapi uvicorn pymysql pandas matplotlib reportlab
# (fastapi是Web框架, pymysql连数据库, pandas做统计, reportlab生成PDF)
```

------

### 4. 针对课程报告的架构描述建议

在你的《软件工程课程设计报告》的“系统架构设计”一节中，你可以这样描述你的设计：

> **系统采用基于 B/S 结构的“前后端分离 + 面向服务（SOA）”混合架构。**
>
> 1. 表现层（Frontend）：采用 Vue.js 3 框架结合 Element Plus 组件库。负责页面的响应式渲染与用户交互，通过 Axios 异步发送 RESTful 请求与后端通信，实现了界面与数据的完全解耦。
>    2. 业务逻辑层（Core Backend）：采用 ASP.NET Core WebAPI。作为系统的网关入口，承担用户身份认证、设备与实验数据的 CRUD 管理以及服务调度的职责。利用 C# 的强类型特性与 EF Core 确保了数据访问的安全与高效 2。
>    3. 计算服务层（Calculation Service）：采用 Python (FastAPI)。针对系统对“统计检测数量”和“PDF 报告生成”的特殊需求 3，利用 Python 强大的数据分析生态（Pandas, Matplotlib）独立部署微服务，专门处理复杂的计算任务。
>    4. 数据层（Persistence）：采用 MySQL 8.0 数据库。作为统一的数据存储中心，支撑两套后端服务的数据读写需求 4。

你可以开始按照上面的命令初始化项目了。如果在连接数据库或者 Vue 调用 .NET 接口时遇到跨域（CORS）问题，随时问我，那是新手最容易卡住的地方。





下面开始配置.net连接服务器。

```bash
# 安装 EF Core 命令行工具
dotnet tool install --global dotnet-ef
# 修复版本
dotnet add package Microsoft.EntityFrameworkCore --version 9.0.0
dotnet add package Microsoft.EntityFrameworkCore.Design --version 9.0.0
dotnet add package Pomelo.EntityFrameworkCore.MySql --version 9.0.0

dotnet ef dbcontext scaffold "Server=localhost;Port=3306;Database=appdb;User=root;Password=151811;" Pomelo.EntityFrameworkCore.MySql -o Models -c AppDbContext -f
```

伺候在models中会有生成的.cs文件

配置Swagger 方便调试接口

```bash
dotnet add package Swashbuckle.AspNetCore
```

修改Program.cs

```c#
using backend_core.Models;           // 引用刚才生成的数据库模型
using Microsoft.EntityFrameworkCore; // 引用 EF Core 数据库工具

var builder = WebApplication.CreateBuilder(args);

// ==================== 1. 配置数据库 ====================
// 这里的字符串对应你的 MySQL: root / 151811
var connectionString = "Server=localhost;Port=3306;Database=appdb;User=root;Password=151811;";

// 注册 AppDbContext，让系统知道怎么连数据库
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseMySql(connectionString, ServerVersion.AutoDetect(connectionString)));

// ==================== 2. 配置跨域 (CORS) ====================
// 允许 Vue (localhost:5173) 访问后端
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowVue",
        policy =>
        {
            policy.WithOrigins("http://localhost:5173") // Vue 的地址
                  .AllowAnyHeader()
                  .AllowAnyMethod();
        });
});

// ==================== 3. 注册控制器服务 ====================
// 重要：这行代码让系统能找到你写的 DevicesController
builder.Services.AddControllers();

// 配置 Swagger (API 文档页面)
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

// ==================== 4. 配置 HTTP 请求管道 ====================

if (app.Environment.IsDevelopment())
{
    // 开发模式下开启 Swagger 页面
    app.UseSwagger();
    app.UseSwaggerUI();
}

// 启用跨域策略 (必须放在 UseAuthorization 之前)
app.UseCors("AllowVue");

app.UseHttpsRedirection();

app.UseAuthorization();

// 自动寻找并加载 Controllers 文件夹里的接口
app.MapControllers(); 

app.Run();
```

