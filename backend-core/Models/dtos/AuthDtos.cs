using System.ComponentModel.DataAnnotations;

namespace backend_core.Models
{
    // 专门用于【注册】的数据包
    // 包含了账号信息 + 业务信息(电话)
    public class RegisterDto
    {
        [Required(ErrorMessage = "用户名不能为空")]
        public string Username { get; set; } = string.Empty;

        [Required(ErrorMessage = "密码不能为空")]
        [MinLength(6, ErrorMessage = "密码至少6位")]
        public string Password { get; set; } = string.Empty;

        // 这个字段不存 SysUser 表，而是存 Inspector 表
        public string Phone { get; set; } = string.Empty;
    }

    // 专门用于【登录】的数据包
    // 只需要用户名和密码
    public class LoginDto
    {
        [Required]
        public string Username { get; set; } = string.Empty;

        [Required]
        public string Password { get; set; } = string.Empty;
    }
}