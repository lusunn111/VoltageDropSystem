namespace backend_core.Models
{
    public class ExperimentQueryDto
    {
        public long? ExperimentId { get; set; }   // 精确查某次实验
        public string? DeviceId { get; set; }     // 查某设备的
        public long? InspectorId { get; set; }    // 查某人的
        public DateTime? StartDate { get; set; }  // 时间范围起
        public DateTime? EndDate { get; set; }    // 时间范围止
    }
}