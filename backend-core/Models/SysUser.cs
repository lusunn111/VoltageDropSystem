using System.ComponentModel.DataAnnotations;

namespace backend_core.Models
{
    public class SysUser
    {
        [Key]
        public int Id { get; set; }

        [Required]
        public string Username { get; set; } = string.Empty;

        [Required] // 注意：这里存的是加密后的哈希值，不是明文！
        public string PasswordHash { get; set; } = string.Empty;

        public string Role { get; set; } = "User"; // Admin 或 User
    }

    // 登录时前端传过来的数据包
    public class LoginDto 
    {
        public string Username { get; set; }
        public string Password { get; set; }
    }
}