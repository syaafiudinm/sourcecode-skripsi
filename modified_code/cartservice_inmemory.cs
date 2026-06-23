// ============================================================
// B.3 Konfigurasi Cartservice — In-Memory Store
// File: src/cartservice/Program.cs
// ============================================================
//
// Menggunakan in-memory store sebagai pengganti Redis
// karena protokol Redis tidak kompatibel dengan Cloud Run.
// Diterapkan pada KEDUA deployment (GKE dan Cloud Run)
// untuk memastikan fair comparison.

// Konfigurasi yang digunakan (in-memory):
builder.Services.AddSingleton<ICartStore>(new InMemoryCartStore());

// Konfigurasi asli yang dinonaktifkan (Redis):
// var redisAddress = Environment.GetEnvironmentVariable("REDIS_ADDR");
// builder.Services.AddSingleton<ICartStore>(new RedisCartStore(redisAddress));