using backend_core.Models;           // 引用刚才生成的数据库模型
using Microsoft.EntityFrameworkCore; // 引用 EF Core 数据库工具
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;
using System.Text;
using System.Text.Json.Serialization;

var builder = WebApplication.CreateBuilder(args);

// 1. 添加 JWT 鉴权服务
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuerSigningKey = true,
            IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes("ThisIsAVeryLongSecretKeyForVoltageDropSystemToSatisfyHmacSha512SecurityRequirement_MakeItLongerThan64Bytes!")),
            ValidateIssuer = false,
            ValidateAudience = false
        };
    });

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
builder.Services.AddControllers()
    .AddJsonOptions(options =>
    {
        // 关键配置：忽略循环引用
        options.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles;
        // 添加 DateOnly 支持
        options.JsonSerializerOptions.Converters.Add(new backend_core.Converters.DateOnlyJsonConverter());
        // 可选：格式化输出，让 JSON 好看一点（开发阶段很有用）
        options.JsonSerializerOptions.WriteIndented = true; 
    });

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

app.UseAuthentication(); // 先验票
app.UseAuthorization();

// 自动寻找并加载 Controllers 文件夹里的接口
app.MapControllers(); 

app.Run();