using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class InspectorsController : ControllerBase
    {
        private readonly AppDbContext _context;

        public InspectorsController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Inspectors
        [HttpGet]
        public async Task<ActionResult<IEnumerable<Inspector>>> GetInspectors()
        {
            return await _context.Inspectors.ToListAsync();
        }

        // GET: api/Inspectors/search
        [HttpGet("search")]
        public async Task<ActionResult<IEnumerable<Inspector>>> Search([FromQuery] InspectorQueryDto query)
        {
            var q = _context.Inspectors.AsQueryable();

            // 1. 精确查 ID
            if (query.InspectorId.HasValue)
                q = q.Where(i => i.InspectorId == query.InspectorId);

            // 2. 模糊查姓名
            if (!string.IsNullOrEmpty(query.Name))
                q = q.Where(i => i.Name.Contains(query.Name));

            // 3. 模糊查电话
            if (!string.IsNullOrEmpty(query.Phone))
                q = q.Where(i => i.Phone.Contains(query.Phone));

            return await q.ToListAsync();
        }

        // GET: api/Inspectors/5
        [HttpGet("{id}")]
        public async Task<ActionResult<Inspector>> GetInspector(long id)
        {
            var inspector = await _context.Inspectors.FindAsync(id);
            if (inspector == null) return NotFound();
            return inspector;
        }

        // POST: api/Inspectors
        [HttpPost]
        public async Task<ActionResult<Inspector>> PostInspector(Inspector inspector)
        {
            _context.Inspectors.Add(inspector);
            await _context.SaveChangesAsync();
            return CreatedAtAction("GetInspector", new { id = inspector.InspectorId }, inspector);
        }

        // PUT: api/Inspectors/5
        [HttpPut("{id}")]
        public async Task<IActionResult> PutInspector(long id, Inspector inspector)
        {
            if (id != inspector.InspectorId) return BadRequest();
            _context.Entry(inspector).State = EntityState.Modified;
            try { await _context.SaveChangesAsync(); }
            catch (DbUpdateConcurrencyException)
            {
                if (!_context.Inspectors.Any(e => e.InspectorId == id)) return NotFound();
                else throw;
            }
            return NoContent();
        }

        // DELETE: api/Inspectors/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteInspector(long id)
        {
            var inspector = await _context.Inspectors.FindAsync(id);
            if (inspector == null) return NotFound();
            _context.Inspectors.Remove(inspector);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}