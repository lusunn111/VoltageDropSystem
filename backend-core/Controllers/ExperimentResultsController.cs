using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class ExperimentResultsController : ControllerBase
    {
        private readonly AppDbContext _context;

        public ExperimentResultsController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/ExperimentResults
        [HttpGet]
        public async Task<ActionResult<IEnumerable<ExperimentResult>>> GetExperimentResults()
        {
            return await _context.ExperimentResults
                                 .Include(r => r.Item)
                                 .ToListAsync();
        }

        // GET: api/ExperimentResults/search (全能查询)
        [HttpGet("search")]
        public async Task<ActionResult<IEnumerable<ExperimentResult>>> Search([FromQuery] ExperimentResultQueryDto query)
        {
            // 包含 Item 信息以便前端显示 "PT1", "100V" 等
            var q = _context.ExperimentResults.Include(r => r.Item).AsQueryable();

            // 1. 精确查某条结果
            if (query.ResultId.HasValue)
                q = q.Where(r => r.ResultId == query.ResultId);

            // 2. 查属于某次实验的所有结果
            if (query.ExperimentId.HasValue)
                q = q.Where(r => r.ExperimentId == query.ExperimentId);

            // 3. 查特定项目 (比如所有 PT1 的结果)
            if (query.ItemId.HasValue)
                q = q.Where(r => r.ItemId == query.ItemId);

            // 4. 查合格/不合格
            if (query.PassFlag.HasValue)
                q = q.Where(r => r.PassFlag == (query.PassFlag != 0));

            return await q.ToListAsync();
        }

        // GET: api/ExperimentResults/5
        [HttpGet("{id}")]
        public async Task<ActionResult<ExperimentResult>> GetExperimentResult(long id)
        {
            var experimentResult = await _context.ExperimentResults.FindAsync(id);
            if (experimentResult == null) return NotFound();
            return experimentResult;
        }

        // POST: api/ExperimentResults
        [HttpPost]
        public async Task<ActionResult<ExperimentResult>> PostExperimentResult(ExperimentResult experimentResult)
        {
            // 关键：防止重复创建 TestItem
            experimentResult.Item = null;
            
            _context.ExperimentResults.Add(experimentResult);
            await _context.SaveChangesAsync();
            return CreatedAtAction("GetExperimentResult", new { id = experimentResult.ResultId }, experimentResult);
        }

        // PUT: api/ExperimentResults/5
        [HttpPut("{id}")]
        public async Task<IActionResult> PutExperimentResult(long id, ExperimentResult experimentResult)
        {
            if (id != experimentResult.ResultId) return BadRequest();
            _context.Entry(experimentResult).State = EntityState.Modified;
            try { await _context.SaveChangesAsync(); }
            catch (DbUpdateConcurrencyException)
            {
                if (!_context.ExperimentResults.Any(e => e.ResultId == id)) return NotFound();
                else throw;
            }
            return NoContent();
        }

        // DELETE: api/ExperimentResults/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteExperimentResult(long id)
        {
            var experimentResult = await _context.ExperimentResults.FindAsync(id);
            if (experimentResult == null) return NotFound();
            _context.ExperimentResults.Remove(experimentResult);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}
