namespace backend_core.Models
{
    public class ExperimentResultQueryDto
    {
        public long? ResultId { get; set; }     // 查特定结果
        public long? ExperimentId { get; set; } // 查某次实验下的所有结果
        public long? ItemId { get; set; }       // 查所有 PT1 的结果
        public sbyte? PassFlag { get; set; }    // 查合格(1)/不合格(0)
    }
}