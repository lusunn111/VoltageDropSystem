namespace backend_core.Models
{
    public class InspectorQueryDto
    {
        public long? InspectorId { get; set; } // 查特定 ID 的人
        public string? Name { get; set; }      // 模糊查姓名
        public string? Phone { get; set; }     // 模糊查电话
    }
}