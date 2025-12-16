using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class TestItemsController : ControllerBase
    {
        private readonly AppDbContext _context;

        public TestItemsController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/TestItems
        [HttpGet]
        public async Task<ActionResult<IEnumerable<TestItem>>> GetTestItems()
        {
            return await _context.TestItems.ToListAsync();
        }

        // GET: api/TestItems/search
        [HttpGet("search")]
        public async Task<ActionResult<IEnumerable<TestItem>>> Search([FromQuery] TestItemQueryDto query)
        {
            var q = _context.TestItems.AsQueryable();

            // 1. 精确查 ID
            if (query.ItemId.HasValue)
                q = q.Where(t => t.ItemId == query.ItemId);

            // 2. 模糊查档位 (如 "100V")
            if (!string.IsNullOrEmpty(query.Gear))
                q = q.Where(t => t.Gear.Contains(query.Gear));
            
            // 3. 精确查百分比 (如 20.0)
            if (query.Percent.HasValue)
                q = q.Where(t => t.Percent == query.Percent);

            // 4. 精确查参考值
            if (query.MeasuredValue.HasValue)
                q = q.Where(t => t.MeasuredValue == query.MeasuredValue);

            return await q.ToListAsync();
        }

        // GET: api/TestItems/5
        [HttpGet("{id}")]
        public async Task<ActionResult<TestItem>> GetTestItem(long id)
        {
            var testItem = await _context.TestItems.FindAsync(id);
            if (testItem == null) return NotFound();
            return testItem;
        }

        // POST: api/TestItems
        [HttpPost]
        public async Task<ActionResult<TestItem>> PostTestItem(TestItem testItem)
        {
            _context.TestItems.Add(testItem);
            await _context.SaveChangesAsync();
            return CreatedAtAction("GetTestItem", new { id = testItem.ItemId }, testItem);
        }

        // PUT: api/TestItems/5
        [HttpPut("{id}")]
        public async Task<IActionResult> PutTestItem(long id, TestItem testItem)
        {
            if (id != testItem.ItemId) return BadRequest();
            _context.Entry(testItem).State = EntityState.Modified;
            try { await _context.SaveChangesAsync(); }
            catch (DbUpdateConcurrencyException)
            {
                if (!_context.TestItems.Any(e => e.ItemId == id)) return NotFound();
                else throw;
            }
            return NoContent();
        }

        // DELETE: api/TestItems/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteTestItem(long id)
        {
            var testItem = await _context.TestItems.FindAsync(id);
            if (testItem == null) return NotFound();
            _context.TestItems.Remove(testItem);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}