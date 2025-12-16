using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class DevicesController : ControllerBase
    {
        // 🏠 这里是类的内部
        private readonly AppDbContext _context;

        // 构造函数：注入数据库上下文
        public DevicesController(AppDbContext context)
        {
            _context = context;
        }

        // ==================== 接口 1: 获取所有设备 ====================
        // GET: api/Devices
        [HttpGet]
        public async Task<ActionResult<IEnumerable<Device>>> GetDevices()
        {
            return await _context.Devices.ToListAsync();
        }

        // ==================== 接口 2: 综合查询 (你刚才报错的部分) ====================
        // GET: api/Devices/search?name=互感器
        [HttpGet("search")]
        public async Task<ActionResult<IEnumerable<Device>>> SearchDevices([FromQuery] DeviceQueryDto query)
        {
            // 1. 拿到“全表”的查询构建器
            var q = _context.Devices.AsQueryable();

            // 2. 动态拼接条件
            if (!string.IsNullOrEmpty(query.Name))
            {
                q = q.Where(d => d.Name.Contains(query.Name));
            }
            if (!string.IsNullOrEmpty(query.Model))
            {
                q = q.Where(d => d.Model.Contains(query.Model));
            }
            if (!string.IsNullOrEmpty(query.Manufacturer))
            {
                q = q.Where(d => d.Manufacturer.Contains(query.Manufacturer));
            }
            // 处理时间范围
            if (query.StartDate.HasValue)
            {
                // 🛠️ 修复点：把 DateTime 转成 DateOnly
                var start = DateOnly.FromDateTime(query.StartDate.Value);
                q = q.Where(d => d.SubmitDate >= start);
            }
            if (query.EndDate.HasValue)
            {
                // 🛠️ 修复点：把 DateTime 转成 DateOnly
                var end = DateOnly.FromDateTime(query.EndDate.Value);
                q = q.Where(d => d.SubmitDate <= end);
            }

            // 3. 执行查询并返回
            return await q.ToListAsync();
        }

        // ==================== 接口 3: 根据ID获取单个 ====================
        // GET: api/Devices/DEV2023001
        [HttpGet("{id}")]
        public async Task<ActionResult<Device>> GetDevice(string id)
        {
            var device = await _context.Devices.FindAsync(id);
            if (device == null) return NotFound();
            return device;
        }

        // ==================== 接口 4: 删除设备 ====================
        // DELETE: api/Devices/DEV2023001
        [HttpDelete("{id}")]
        public async Task<IActionResult> DeleteDevice(string id)
        {
            var device = await _context.Devices.FindAsync(id);
            if (device == null) return NotFound();

            _context.Devices.Remove(device);
            await _context.SaveChangesAsync();
            return NoContent();
        }
        // ==================== 接口 5: 添加新设备 (Create) ====================
        // POST: api/Devices
        [HttpPost]
        public async Task<ActionResult<Device>> AddDevice(Device device)
        {
            // 1. 检查是不是已经有这个 ID 了 (防止重复)
            if (DeviceExists(device.DeviceId))
            {
                return Conflict("该设备编号已存在！");
            }

            // 2. 添加到数据库
            _context.Devices.Add(device);
            await _context.SaveChangesAsync();

            // 3. 返回 201 Created 状态码，并把新生成的数据吐回去
            return CreatedAtAction("GetDevice", new { id = device.DeviceId }, device);
        }

        // ==================== 接口 6: 修改设备信息 (Update) ====================
        // PUT: api/Devices/DEV2023001
        [HttpPut("{id}")]
        public async Task<IActionResult> UpdateDevice(string id, Device device)
        {
            // 1. 安全检查：URL 里的 ID 和 传进来的数据 ID 是否一致？
            if (id != device.DeviceId)
            {
                return BadRequest("ID 不匹配");
            }

            // 2. 告诉数据库：这个对象的数据变了，请准备更新
            _context.Entry(device).State = EntityState.Modified;

            try
            {
                // 3. 提交修改
                await _context.SaveChangesAsync();
            }
            catch (DbUpdateConcurrencyException)
            {
                // 并发冲突处理（万一刚才有人把它删了）
                if (!DeviceExists(id))
                {
                    return NotFound();
                }
                else
                {
                    throw;
                }
            }

            // 4. 更新成功，通常返回 204 No Content
            return NoContent();
        }

        // ========== 辅助方法：检查设备是否存在 ==========
        private bool DeviceExists(string id)
        {
            return _context.Devices.Any(e => e.DeviceId == id);
        }
    } // 🏠 类在这里结束
}