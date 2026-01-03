# Mermaid流程图代码

本文档提供报告中所有流程图的Mermaid代码，可以直接复制到 https://mermaid.live/ 生成可视化流程图。

---

## 📊 第四章：系统设计流程图

### 图4-1 系统三层架构图

**用途**: 展示前后端分离的三层架构
**位置**: 第四章 4.1 系统架构设计

```mermaid
graph TB
    subgraph "表示层 (Presentation Layer)"
        A1[Vue 3 前端]
        A2[Element Plus UI]
        A3[ECharts 图表]
        A4[Vue Router 路由]
        A5[Pinia 状态管理]
    end

    subgraph "业务逻辑层 (Business Logic Layer)"
        B1[.NET Core Web API]
        B2[Python FastAPI]
        B3[JWT 认证服务]
        B4[CRUD 业务逻辑]
        B5[数据分析服务]
        B6[PDF 报告生成]
    end

    subgraph "数据访问层 (Data Access Layer)"
        C1[Entity Framework Core]
        C2[SQL Server 数据库]
        C3[数据表操作]
        C4[联表查询]
    end

    A1 -->|HTTP/RESTful API| B1
    A1 -->|数据分析请求| B2
    A2 --> A1
    A3 --> A1
    A4 --> A1
    A5 --> A1

    B1 --> B3
    B1 --> B4
    B1 --> C1
    B2 --> B5
    B2 --> B6
    B2 --> C2

    C1 --> C3
    C1 --> C4
    C3 --> C2
    C4 --> C2

    style A1 fill:#42b983,stroke:#2c3e50,color:#fff
    style B1 fill:#512BD4,stroke:#2c3e50,color:#fff
    style B2 fill:#3776AB,stroke:#2c3e50,color:#fff
    style C2 fill:#CC2927,stroke:#2c3e50,color:#fff
```

---

### 图4-2 数据库ER图（实体关系图）

**用途**: 展示7张数据库表之间的关系
**位置**: 第四章 4.3 数据库设计

```mermaid
erDiagram
    Users ||--o{ Experiments : "执行"
    Inspectors ||--o{ Experiments : "参与"
    Devices ||--o{ Experiments : "被检测"
    Experiments ||--o| Results : "产生"
    Categories ||--o{ Devices : "分类"

    Users {
        int UserId PK
        string Username
        string PasswordHash
        string Role
        datetime CreatedAt
    }

    Inspectors {
        int InspectorId PK
        string Name
        string CertificateNo
        string Phone
        string Email
    }

    Devices {
        int DeviceId PK
        string DeviceNumber UK
        string Name
        string Model
        string Manufacturer
        int CategoryId FK
        date PurchaseDate
    }

    Categories {
        int CategoryId PK
        string Name
        string Description
    }

    Experiments {
        int ExperimentId PK
        int DeviceId FK
        int InspectorId FK
        datetime ExperimentTime
        float Temperature
        float Humidity
        string Remarks
    }

    Results {
        int ResultId PK
        int ExperimentId FK
        float RatioDifference
        float PhaseDifference
        string Conclusion
    }
```

---

## 🔄 第三章：功能流程图

### 图3-1 报告生成流程图

**用途**: 展示从用户点击到PDF下载的完整流程
**位置**: 第三章 3.2.5 报告生成模块

```mermaid
flowchart TD
    Start([用户点击下载报告]) --> SelectExp[选择实验记录]
    SelectExp --> ClickBtn[点击下载报告按钮]
    ClickBtn --> FrontReq[前端发送HTTP请求<br/>GET /report/download/{experimentId}]

    FrontReq --> BackendRecv{Python后端接收请求}

    BackendRecv --> ValidateExp[验证实验ID是否存在]
    ValidateExp -->|不存在| Return404[返回404错误]
    ValidateExp -->|存在| QueryDB[(联表查询数据库)]

    QueryDB --> JoinTables[连接4张表:<br/>Experiments + Devices<br/>+ Inspectors + Results]
    JoinTables --> FetchData[获取完整数据]

    FetchData --> CreatePDF[创建PDF文档<br/>使用ReportLab]
    CreatePDF --> DrawHeader[绘制报告头<br/>标题、编号、日期]
    DrawHeader --> DrawDeviceInfo[绘制设备信息<br/>名称、型号、厂商]
    DrawDeviceInfo --> DrawEnv[绘制检定环境<br/>温度、湿度]
    DrawEnv --> DrawData[绘制检定数据表格<br/>比差、相位差]
    DrawData --> DrawConclusion[绘制检定结论<br/>合格/不合格]
    DrawConclusion --> DrawSignature[绘制签名区<br/>检定员、审核员]

    DrawSignature --> SavePDF[保存PDF到内存流]
    SavePDF --> ReturnStream[返回PDF文件流<br/>Content-Type: application/pdf]

    ReturnStream --> FrontRecv[前端接收Blob数据]
    FrontRecv --> CreateBlob[创建Blob对象]
    CreateBlob --> CreateUrl[创建临时下载URL]
    CreateUrl --> TriggerDownload[触发浏览器下载]
    TriggerDownload --> CleanUp[清理临时URL]
    CleanUp --> End([下载完成])

    Return404 --> ShowError[前端显示错误提示]
    ShowError --> EndError([结束])

    style CreatePDF fill:#3776AB,stroke:#2c3e50,color:#fff
    style QueryDB fill:#CC2927,stroke:#2c3e50,color:#fff
    style FrontReq fill:#42b983,stroke:#2c3e50,color:#fff
```

---

### 图3-2 批量导入流程图

**用途**: 展示Excel/CSV批量导入的完整流程
**位置**: 第三章 3.2.2 数据输入模块

```mermaid
flowchart TD
    Start([用户点击批量导入]) --> SelectFile[选择Excel/CSV文件]
    SelectFile --> ValidateFormat{检查文件格式}

    ValidateFormat -->|不支持| ShowFormatError[显示错误提示:<br/>不支持的文件格式]
    ValidateFormat -->|支持| UploadFile[前端上传文件]

    UploadFile --> BackendRecv[Python后端接收文件<br/>POST /import/data]

    BackendRecv --> ReadFile{读取文件内容}
    ReadFile -->|Excel| UsePandasExcel[使用 pandas.read_excel]
    ReadFile -->|CSV| UsePandasCSV[使用 pandas.read_csv]

    UsePandasExcel --> MapColumns[字段映射:<br/>中文表头→英文字段名]
    UsePandasCSV --> MapColumns

    MapColumns --> ValidateData{数据验证}
    ValidateData --> CheckRequired[检查必填字段]
    ValidateData --> CheckType[验证数据类型]
    ValidateData --> CheckRange[验证数据范围]
    ValidateData --> CheckDup[检测重复数据]

    CheckRequired -->|缺少字段| ReturnFieldError[返回400错误:<br/>缺少必填字段]
    CheckType -->|类型错误| ReturnTypeError[返回400错误:<br/>数据类型错误]
    CheckRange -->|超出范围| ReturnRangeError[返回400错误:<br/>数据超出范围]
    CheckDup -->|存在重复| ReturnDupError[返回400错误:<br/>数据已存在]

    CheckRequired -->|通过| InsertDB[(批量插入数据库)]
    CheckType -->|通过| InsertDB
    CheckRange -->|通过| InsertDB
    CheckDup -->|通过| InsertDB

    InsertDB --> CommitTrans[提交事务]
    CommitTrans --> ReturnSuccess[返回成功响应:<br/>成功导入N条数据]

    ReturnSuccess --> FrontRecv[前端接收成功响应]
    FrontRecv --> ShowSuccessMsg[显示成功提示]
    ShowSuccessMsg --> RefreshList[刷新数据列表]
    RefreshList --> End([完成])

    ShowFormatError --> EndError([结束])
    ReturnFieldError --> EndError
    ReturnTypeError --> EndError
    ReturnRangeError --> EndError
    ReturnDupError --> EndError

    style UsePandasExcel fill:#3776AB,stroke:#2c3e50,color:#fff
    style InsertDB fill:#CC2927,stroke:#2c3e50,color:#fff
    style ValidateData fill:#f39c12,stroke:#2c3e50,color:#fff
```

---

### 图3-3 用户认证流程图

**用途**: 展示JWT认证的完整流程
**位置**: 第三章 3.2.1 用户管理模块

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant F as Vue 3 前端
    participant N as .NET Core API
    participant DB as SQL Server

    U->>F: 1. 输入用户名密码
    F->>N: 2. POST /Users/login<br/>{username, password}
    N->>DB: 3. 查询用户信息
    DB-->>N: 4. 返回用户数据

    alt 用户名密码正确
        N->>N: 5. 验证密码<br/>(BCrypt)
        N->>N: 6. 生成JWT Token<br/>(有效期24小时)
        N-->>F: 7. 返回Token<br/>{token, userId, role}
        F->>F: 8. 存储到localStorage<br/>localStorage.setItem('token')
        F->>U: 9. 跳转到仪表盘<br/>router.push('/dashboard')
    else 用户名或密码错误
        N-->>F: 7. 返回401错误<br/>{error: '认证失败'}
        F->>U: 8. 显示错误提示<br/>ElMessage.error('用户名或密码错误')
    end

    Note over U,DB: 后续请求都携带Token

    U->>F: 9. 访问受保护页面
    F->>F: 10. 从localStorage读取Token
    F->>N: 11. GET /api/data<br/>Headers: Authorization: Bearer {token}
    N->>N: 12. 验证Token签名和过期时间

    alt Token有效
        N-->>F: 13. 返回请求数据
        F->>U: 14. 显示页面内容
    else Token无效或过期
        N-->>F: 13. 返回401错误
        F->>F: 14. 清除Token<br/>localStorage.removeItem('token')
        F->>U: 15. 跳转到登录页<br/>router.push('/login')
    end

    style N fill:#512BD4,stroke:#2c3e50,color:#fff
    style DB fill:#CC2927,stroke:#2c3e50,color:#fff
    style F fill:#42b983,stroke:#2c3e50,color:#fff
```

---

## 🔐 第六章：测试流程图

### 图6-1 系统测试流程

**用途**: 展示系统测试的完整流程
**位置**: 第六章 6.1 测试环境与测试策略

```mermaid
flowchart TD
    Start([开始系统测试]) --> Plan[制定测试计划]
    Plan --> Prepare[准备测试环境]

    Prepare --> SetupData[准备测试数据<br/>100条设备、50条实验]

    SetupData --> UnitTest[单元测试]

    UnitTest --> TestAuth{测试用户认证}
    TestAuth --> TestLogin[测试登录功能]
    TestAuth --> TestToken[测试Token验证]

    TestLogin --> IntegrateTest[集成测试]
    TestToken --> IntegrateTest

    IntegrateTest --> TestAPI{测试API接口}
    TestAPI --> TestCRUD[测试增删改查]
    TestAPI --> TestImport[测试批量导入]
    TestAPI --> TestReport[测试报告生成]

    TestCRUD --> SystemTest[系统测试]
    TestImport --> SystemTest
    TestReport --> SystemTest

    SystemTest --> TestFunction{功能测试}
    TestFunction --> TestAllModules[测试所有功能模块<br/>82个测试用例]

    TestAllModules --> TestNonFunc[非功能测试]

    TestNonFunc --> TestPerf{性能测试}
    TestPerf --> MeasureResponse[测量响应时间]
    TestPerf --> TestConcurrent[测试并发性能]

    TestNonFunc --> TestCompat{兼容性测试}
    TestCompat --> TestBrowsers[测试多种浏览器]
    TestCompat --> TestResolutions[测试多种分辨率]

    TestNonFunc --> TestSecurity{安全测试}
    TestSecurity --> TestSQLInjection[测试SQL注入防护]
    TestSecurity --> TestXSS[测试XSS防护]
    TestSecurity --> TestAuth2[测试认证授权]

    MeasureResponse --> AnalyzeResults[分析测试结果]
    TestConcurrent --> AnalyzeResults
    TestBrowsers --> AnalyzeResults
    TestResolutions --> AnalyzeResults
    TestSQLInjection --> AnalyzeResults
    TestXSS --> AnalyzeResults
    TestAuth2 --> AnalyzeResults

    AnalyzeResults --> CheckPass{测试通过率}
    CheckPass -->|100%| GenerateReport[生成测试报告]
    CheckPass -->|<100%| FixBugs[修复发现的问题]
    FixBugs --> RegressTest[回归测试]
    RegressTest --> AnalyzeResults

    GenerateReport --> Document[撰写测试文档]
    Document --> End([测试完成])

    style UnitTest fill:#3498db,stroke:#2c3e50,color:#fff
    style IntegrateTest fill:#9b59b6,stroke:#2c3e50,color:#fff
    style SystemTest fill:#e74c3c,stroke:#2c3e50,color:#fff
    style TestNonFunc fill:#f39c12,stroke:#2c3e50,color:#fff
```

---

## 🎯 附录：系统操作流程图

### 附录图-1 系统完整操作流程

**用途**: 展示从登录到报告生成的完整用户操作流程
**位置**: 附录D 系统操作流程

```mermaid
flowchart TD
    Start([用户访问系统]) --> Login{登录系统}
    Login --> InputCreds[输入用户名密码]
    InputCreds --> ClickLogin[点击登录按钮]
    ClickLogin --> ValidateCreds{验证凭证}

    ValidateCreds -->|成功| Dashboard[进入仪表盘]
    ValidateCreds -->|失败| ShowLoginError[显示错误提示]
    ShowLoginError --> Login

    Dashboard --> SelectFunc{选择功能}

    SelectFunc -->|数据录入| InputMenu[进入数据输入管理]
    SelectFunc -->|数据管理| ManageMenu[进入数据采集管理]
    SelectFunc -->|统计分析| StatsMenu[进入查询统计看板]
    SelectFunc -->|报告生成| ReportMenu[进入报告打印功能]

    InputMenu --> Choice{选择录入方式}

    Choice -->|手动录入| ManualForm[打开表单]
    ManualForm --> FillData[填写数据]
    FillData --> AutoSave[自动保存草稿]
    AutoSave --> ClickSubmit[点击提交按钮]
    ClickSubmit --> ValidateForm{表单验证}

    ValidateForm -->|通过| SaveDB[(保存到数据库)]
    ValidateForm -->|失败| ShowFormError[显示验证错误]
    ShowFormError --> FillData

    SaveDB --> ShowSuccess[显示成功提示]
    ShowSuccess --> Dashboard

    Choice -->|批量导入| BatchImport[批量导入界面]
    BatchImport --> UploadFile[上传Excel/CSV]
    UploadFile --> BackendValidate[后端验证数据]
    BackendValidate -->|通过| BatchInsert[(批量插入数据库)]
    BackendValidate -->|失败| ShowImportError[显示导入错误]
    BatchInsert --> ShowImportSuccess[显示导入成功]
    ShowImportSuccess --> Dashboard
    ShowImportError --> BatchImport

    ManageMenu --> ShowList[显示数据列表]
    ShowList --> SearchData{搜索筛选}
    SearchData -->|设置条件| ApplyFilter[应用筛选]
    ApplyFilter --> ShowFiltered[显示筛选结果]
    ShowFiltered --> OperateData{数据操作}

    OperateData -->|编辑| EditData[编辑数据]
    OperateData -->|删除| ConfirmDelete[确认删除]
    OperateData -->|查看| ViewDetail[查看详情]

    EditData --> SaveEdit[保存修改]
    ConfirmDelete -->|确认| DeleteDB[(从数据库删除)]
    ConfirmDelete -->|取消| ShowList

    SaveEdit --> ShowList
    DeleteDB --> ShowList
    ViewDetail --> ShowList

    StatsMenu --> LoadStats[加载统计数据]
    LoadStats --> ShowKPI[显示KPI卡片]
    ShowKPI --> ShowCharts[显示统计图表]

    ShowCharts --> ChartFilter{图表筛选}
    ChartFilter -->|设置条件| UpdateCharts[更新图表数据]
    UpdateCharts --> ShowCharts
    ChartFilter -->|清空| ShowAllCharts[显示所有数据]
    ShowAllCharts --> ShowCharts

    ReportMenu --> ShowExpList[显示实验列表]
    ShowExpList --> SelectExp[选择实验记录]
    SelectExp --> ClickDownload[点击下载报告]
    ClickDownload --> GenPDF[后端生成PDF]
    GenPDF --> DownloadFile[浏览器下载文件]
    DownloadFile --> ShowReport[查看PDF报告]

    ShowReport --> PrintReport{打印报告}
    PrintReport -->|打印| CompletePrint[完成打印]
    PrintReport -->|不打印| Dashboard

    CompletePrint --> End([结束])
    ShowFiltered --> ShowList
    ShowList --> Dashboard

    style Dashboard fill:#42b983,stroke:#2c3e50,color:#fff
    style SaveDB fill:#CC2927,stroke:#2c3e50,color:#fff
    style GenPDF fill:#3776AB,stroke:#2c3e50,color:#fff
    style ShowKPI fill:#f39c12,stroke:#2c3e50,color:#fff
```

---

## 📈 统计图表展示

### 图表1：每日检测趋势折线图

**用途**: 展示ECharts折线图的配置
**位置**: 第五章 5.4.2 数据可视化实现

```javascript
// ECharts折线图配置示例
option = {
  title: { text: '每日检测量趋势' },
  xAxis: {
    type: 'category',
    data: ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05']
  },
  yAxis: { type: 'value' },
  series: [{
    data: [12, 15, 10, 18, 14],
    type: 'line',
    smooth: true,
    lineStyle: { color: '#42b983' },
    areaStyle: {
      color: {
        type: 'linear',
        x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [
          { offset: 0, color: 'rgba(66, 185, 131, 0.3)' },
          { offset: 1, color: 'rgba(66, 185, 131, 0.05)' }
        ]
      }
    }
  }]
}
```

---

### 图表2：厂商合格率对比柱状图

**用途**: 展示ECharts柱状图的配置
**位置**: 第五章 5.4.2 数据可视化实现

```javascript
// ECharts柱状图配置示例
option = {
  title: { text: '各厂商合格率对比' },
  xAxis: {
    type: 'category',
    data: ['XX公司', 'YY公司', 'ZZ公司', 'WW公司']
  },
  yAxis: {
    type: 'value',
    max: 100,
    axisLabel: { formatter: '{value}%' }
  },
  series: [{
    data: [95, 88, 92, 85],
    type: 'bar',
    itemStyle: {
      color: function(params) {
        return params.value >= 90 ? '#67c23a' : '#e74c3c'
      }
    },
    label: {
      show: true,
      position: 'top',
      formatter: '{c}%'
    }
  }]
}
```

---

### 图表3：故障原因分布饼图

**用途**: 展示ECharts饼图的配置
**位置**: 第五章 5.4.2 数据可视化实现

```javascript
// ECharts饼图配置示例
option = {
  title: { text: '故障原因分布' },
  series: [{
    type: 'pie',
    radius: ['40%', '70%'],
    data: [
      { value: 35, name: '比差超差' },
      { value: 28, name: '相位差超差' },
      { value: 20, name: '绝缘故障' },
      { value: 12, name: '接线错误' },
      { value: 5, name: '其他' }
    ],
    emphasis: {
      itemStyle: {
        shadowBlur: 10,
        shadowOffsetX: 0,
        shadowColor: 'rgba(0, 0, 0, 0.5)'
      }
    },
    label: {
      show: true,
      formatter: '{b}: {d}%'
    }
  }]
}
```

---

## 🎨 使用Mermaid生成流程图的步骤

### 方法1：在线编辑器（推荐）

1. **访问 Mermaid Live Editor**
   - 打开浏览器，访问 https://mermaid.live/

2. **复制代码**
   - 从本文档复制需要的Mermaid代码

3. **粘贴到编辑器**
   - 将代码粘贴到左侧代码编辑区
   - 右侧会自动预览生成的流程图

4. **调整样式（可选）**
   - 可以修改配色方案
   - 调整节点大小
   - 修改箭头样式

5. **导出图片**
   - 点击右上角"Download"按钮
   - 选择PNG或SVG格式
   - 保存到本地

### 方法2：VS Code插件

1. **安装插件**
   - 在VS Code中安装 "Mermaid Preview" 插件

2. **创建.md文件**
   - 新建一个Markdown文件
   - 粘贴Mermaid代码

3. **预览**
   - 按 Ctrl+Shift+V 预览
   - 或右键选择 "Mermaid: Open Preview"

4. **导出**
   - 在预览中右键图片
   - 选择"另存为图片"

### 方法3：命令行工具

```bash
# 安装Mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# 生成流程图
mmdc -i input.mmd -o output.png
```

---

## 🎯 流程图美化建议

### 配色方案

**主题色**:
- Vue 3前端: `#42b983` (绿色)
- .NET Core: `#512BD4` (紫色)
- Python: `#3776AB` (蓝色)
- SQL Server: `#CC2927` (红色)
- 成功: `#67c23a` (绿色)
- 警告: `#f39c12` (橙色)
- 错误: `#e74c3c` (红色)

### 样式建议

1. **节点大小**
   - 重要节点使用大一点
   - 次要节点使用小一点

2. **字体大小**
   - 标题: 18-20px
   - 正文: 14-16px
   - 注释: 12px

3. **线条样式**
   - 主流程: 实线，加粗
   - 次要流程: 细线
   - 返回流程: 虚线

4. **箭头样式**
   - 正常流程: 标准箭头
   - 条件判断: 菱形节点
   - 数据库: 圆柱形

---

## 📦 流程图文件组织

建议按以下结构组织生成的流程图：

```
流程图/
├── 第四章/
│   ├── 图4-1-系统架构图.png
│   └── 图4-2-数据库ER图.png
├── 第三章/
│   ├── 图3-1-报告生成流程图.png
│   ├── 图3-2-批量导入流程图.png
│   └── 图3-3-用户认证流程图.png
├── 第六章/
│   └── 图6-1-系统测试流程.png
└── 附录/
    └── 附录图-1-系统完整操作流程.png
```

---

## ✅ 检查清单

完成流程图生成后，检查：

- [ ] 所有流程图清晰可读
- [ ] 配色符合要求
- [ ] 箭头方向正确
- [ ] 文字无错别字
- [ ] 文件命名正确
- [ ] 图片分辨率足够（推荐1920×1080）
- [ ] PNG格式（透明背景）

---

**预计流程图数量**: 6-8张
**预计耗时**: 1-2小时
**建议**: 先生成简单的架构图和ER图，再生成复杂的流程图
