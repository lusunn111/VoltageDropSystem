using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using backend_core.Models;

namespace backend_core.Controllers
{
    // 这个标签告诉 Swagger：这是一个 API 控制器
    [Route("api/[controller]")]
    [ApiController]
    public class DevicesController : ControllerBase
    {
        private readonly AppDbContext _context;

        public DevicesController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Devices
        // 这个标签告诉 Swagger：这是一个 HTTP GET 请求接口
        [HttpGet]
        public async Task<ActionResult<IEnumerable<Device>>> GetDevices()
        {
            // 去数据库查所有设备，并返回
            return await _context.Devices.ToListAsync();
        }
    }
}