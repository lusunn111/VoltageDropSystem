using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;
using BCrypt.Net; // 加密库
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
        private readonly IConfiguration _configuration; // 读取配置文件里的密钥

        public AuthController(AppDbContext context, IConfiguration configuration)
        {
            _context = context;
            _configuration = configuration;
        }

        // POST: api/Auth/register
        [HttpPost("register")]
        public async Task<ActionResult<SysUser>> Register(LoginDto request)
        {
            // 1. 检查用户名是否存在
            if (await _context.SysUsers.AnyAsync(u => u.Username == request.Username))
            {
                return BadRequest("用户名已存在");
            }

            // 2. 密码加密 (核心步骤！)
            string passwordHash = BCrypt.Net.BCrypt.HashPassword(request.Password);

            // 3. 创建用户
            var user = new SysUser
            {
                Username = request.Username,
                PasswordHash = passwordHash,
                Role = "Admin" // 默认先给 Admin，后面你可以改逻辑
            };

            _context.SysUsers.Add(user);
            await _context.SaveChangesAsync();

            return Ok(new { message = "注册成功" });
        }

        // POST: api/Auth/login
        [HttpPost("login")]
        public async Task<ActionResult<string>> Login(LoginDto request)
        {
            // 1. 找用户
            var user = await _context.SysUsers.FirstOrDefaultAsync(u => u.Username == request.Username);
            if (user == null)
            {
                return BadRequest("用户不存在");
            }

            // 2. 验证密码 (拿明文和数据库里的哈希比对)
            if (!BCrypt.Net.BCrypt.Verify(request.Password, user.PasswordHash))
            {
                return BadRequest("密码错误");
            }

            // 3. 生成 JWT Token (发门票)
            string token = CreateToken(user);
            
            return Ok(new { token = token, username = user.Username });
        }

        // 辅助方法：生成 Token 字符串
        private string CreateToken(SysUser user)
        {
            List<Claim> claims = new List<Claim>
            {
                new Claim(ClaimTypes.Name, user.Username),
                new Claim(ClaimTypes.Role, user.Role)
            };

            // 密钥：正常应该放在配置文件里，这里为了演示直接写死
            // ⚠️ 注意：这个字符串必须很长，否则报错
            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes("MySuperSecretKeyForVoltageSystem123456!"));

            var creds = new SigningCredentials(key, SecurityAlgorithms.HmacSha512Signature);

            var token = new JwtSecurityToken(
                claims: claims,
                expires: DateTime.Now.AddDays(1), // 门票有效期1天
                signingCredentials: creds
            );

            var jwt = new JwtSecurityTokenHandler().WriteToken(token);
            return jwt;
        }
    }
}