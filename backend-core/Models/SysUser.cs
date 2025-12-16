using System.ComponentModel.DataAnnotations;

namespace backend_core.Models
{
    public class SysUser
    {
        [Key] // ✅ 这里的 Id 才是数据库的主键
        public int Id { get; set; }

        [Required]
        public string Username { get; set; } = string.Empty;

        [Required]
        public string PasswordHash { get; set; } = string.Empty;

        public string Role { get; set; } = "User";

        public long? InspectorId { get; set; } 
    }
}