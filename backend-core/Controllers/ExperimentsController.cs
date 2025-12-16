using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class ExperimentsController : ControllerBase
    {
        private readonly AppDbContext _context;

        public ExperimentsController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Experiments (获取所有，按时间倒序)
        [HttpGet]
        public async Task<ActionResult<IEnumerable<Experiment>>> GetExperiments()
        {
            return await _context.Experiments
                                 .Include(e => e.Device)
                                 .Include(e => e.Inspector)
                                 .OrderByDescending(e => e.ExperimentTime)
                                 .ToListAsync();
        }

        // GET: api/Experiments/search (全能查询)
        [HttpGet("search")]
        public async Task<ActionResult<IEnumerable<Experiment>>> Search([FromQuery] ExperimentQueryDto query)
        {
            var q = _context.Experiments
                            .Include(e => e.Device)
                            .Include(e => e.Inspector)
                            .AsQueryable();

            // 1. 精确查实验 ID
            if (query.ExperimentId.HasValue)
                q = q.Where(e => e.ExperimentId == query.ExperimentId);

            // 2. 查特定设备的实验
            if (!string.IsNullOrEmpty(query.DeviceId))
                q = q.Where(e => e.DeviceId.Contains(query.DeviceId)); // 这里也可以改用 == 精确匹配

            // 3. 查特定检测员的实验
            if (query.InspectorId.HasValue)
                q = q.Where(e => e.InspectorId == query.InspectorId);
            
            // 4. 时间范围查询 (这里数据库是 DateTime，DTO 也是 DateTime，直接比即可)
            if (query.StartDate.HasValue)
                q = q.Where(e => e.ExperimentTime >= query.StartDate.Value);
            
            if (query.EndDate.HasValue)
                q = q.Where(e => e.ExperimentTime <= query.EndDate.Value);

            // 按时间倒序返回
            return await q.OrderByDescending(e => e.ExperimentTime).ToListAsync();
        }

        // GET: api/Experiments/5
        [HttpGet("{id}")]
        public async Task<ActionResult<Experiment>> GetExperiment(long id)
        {
            var experiment = await _context.Experiments
                                           .Include(e => e.Device)
                                           .Include(e => e.Inspector)
                                           .FirstOrDefaultAsync(e => e.ExperimentId == id);

            if (experiment == null) return NotFound();
            return experiment;
        }

        // POST: api/Experiments
        [HttpPost]
        public async Task<ActionResult<Experiment>> PostExperiment(Experiment experiment)
        {
            // 关键：防止 EF Core 尝试创建重复的 Device/Inspector
            experiment.Device = null; 
            experiment.Inspector = null;

            _context.Experiments.Add(experiment);
            await _context.SaveChangesAsync();
            return CreatedAtAction("GetExperiment", new { id = experiment.ExperimentId }, experiment);
        }

        // PUT: api/Experiments/5
        [HttpPut("{id}")]
        public async Task<IActionResult> PutExperiment(long id, Experiment experiment)
        {
            if (id != experiment.ExperimentId) return BadRequest();
            _context.Entry(experiment).State = EntityState.Modified;
            try { await _context.SaveChangesAsync(); }
            catch (DbUpdateConcurrencyException)
            {
                if (!_context.Experiments.Any(e => e.ExperimentId == id)) return NotFound();
                else throw;
            }
            return NoContent();
        }

        // DELETE: api/Experiments/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteExperiment(long id)
        {
            var experiment = await _context.Experiments.FindAsync(id);
            if (experiment == null) return NotFound();
            _context.Experiments.Remove(experiment);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}