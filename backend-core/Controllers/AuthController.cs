using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;
using BCrypt.Net;
using System.Security.Claims;
using Microsoft.IdentityModel.Tokens;
using System.IdentityModel.Tokens.Jwt;
using System.Text;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class AuthController : ControllerBase
    {
        private readonly AppDbContext _context;
        private readonly IConfiguration _configuration;

        public AuthController(AppDbContext context, IConfiguration configuration)
        {
            _context = context;
            _configuration = configuration;
        }

        // POST: api/Auth/register
        // 参数类型改为 RegisterDto
        [HttpPost("register")]
        public async Task<ActionResult<SysUser>> Register(RegisterDto request)
        {
            // 1. 查重 (根据用户名)
            if (await _context.SysUsers.AnyAsync(u => u.Username == request.Username))
            {
                return BadRequest("用户名已存在");
            }

            string passwordHash = BCrypt.Net.BCrypt.HashPassword(request.Password);

            // ==========================================
            // 动作 A: 使用 RegisterDto 里的 Phone 创建检测员
            // ==========================================
            var newInspector = new Inspector
            {
                Name = request.Username, 
                Phone = request.Phone // 👈 从 DTO 取电话
            };
            
            _context.Inspectors.Add(newInspector);
            await _context.SaveChangesAsync(); // 生成 InspectorId

            // ==========================================
            // 动作 B: 使用 RegisterDto 里的 User/Pass 创建账号
            // ==========================================
            var user = new SysUser
            {
                Username = request.Username,
                PasswordHash = passwordHash,
                Role = "User",
                InspectorId = newInspector.InspectorId 
            };

            _context.SysUsers.Add(user);
            await _context.SaveChangesAsync(); // 生成 SysUser.Id (主键)

            return Ok(new { message = "注册成功" });
        }

        // POST: api/Auth/login
        // 参数类型改为 LoginDto
        [HttpPost("login")]
        public async Task<ActionResult<string>> Login(LoginDto request)
        {
            // 登录是根据 Username 查找，但数据库内部是通过 Id 来唯一标识这行记录的
            var user = await _context.SysUsers.FirstOrDefaultAsync(u => u.Username == request.Username);
            
            if (user == null || !BCrypt.Net.BCrypt.Verify(request.Password, user.PasswordHash))
            {
                return BadRequest("用户名或密码错误");
            }

            string token = CreateToken(user);
            
            return Ok(new { 
                token = token, 
                username = user.Username, 
                inspectorId = user.InspectorId 
            });
        }

        // CreateToken 方法保持不变...
        private string CreateToken(SysUser user)
        {
            // ... (保持之前的代码) ...
            // 为了完整性，如果这里红线报错，请把之前的 CreateToken 复制过来
             List<Claim> claims = new List<Claim>
            {
                new Claim(ClaimTypes.Name, user.Username),
                new Claim(ClaimTypes.Role, user.Role)
            };

            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes("ThisIsAVeryLongSecretKeyForVoltageDropSystemToSatisfyHmacSha512SecurityRequirement_MakeItLongerThan64Bytes!"));
            var creds = new SigningCredentials(key, SecurityAlgorithms.HmacSha512Signature);

            var token = new JwtSecurityToken(
                claims: claims,
                expires: DateTime.Now.AddDays(1),
                signingCredentials: creds
            );

            var jwt = new JwtSecurityTokenHandler().WriteToken(token);
            return jwt;
        }
    }
}