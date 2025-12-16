namespace backend_core.Models
{
    // DTO = Data Transfer Object (数据传输对象)
    public class DeviceQueryDto
    {
        // 这里的属性都是可空的 (?)，因为用户可能只填其中一项
        public string? Name { get; set; }        // 设备名称 (支持模糊)
        public string? Model { get; set; }       // 型号
        public string? Manufacturer { get; set; } // 制造商
        public DateTime? StartDate { get; set; }  // 送检开始时间
        public DateTime? EndDate { get; set; }    // 送检结束时间
    }
}