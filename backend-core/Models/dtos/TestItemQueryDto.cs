namespace backend_core.Models
{
    public class TestItemQueryDto
    {
        public long? ItemId { get; set; }     // 精确查 ID
        public string? Gear { get; set; }     // 模糊查档位 (如 "100V")
        public decimal? Percent { get; set; } // 精确查百分比 (如 20.0)
        // 你甚至可以查“参考值”是 100 的项目
        public decimal? MeasuredValue { get; set; } 
    }
}