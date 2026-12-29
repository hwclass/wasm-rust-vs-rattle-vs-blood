// Rattle uses its Rust dialect. The build script adds only its allocator declaration.
// Q12 coordinates. The benchmark calls this on [0,256) x [0,160) with limit <= 96.
#[unsafe(no_mangle)]
pub extern "C" fn pixel(x: i32, y: i32, limit: i32) -> i32 {
    let cx = x * 52 - 9216;
    let cy = y * 52 - 4160;
    let mut a = 0;
    let mut b = 0;
    let mut n = 0;
    while n < limit {
        let aa = a * a;
        let bb = b * b;
        if aa + bb > 67108864 { break; }
        b = (2 * a * b) / 4096 + cy;
        a = (aa - bb) / 4096 + cx;
        n += 1;
    }
    n
}

#[unsafe(no_mangle)]
pub extern "C" fn row(y: i32, limit: i32) -> i32 {
    let mut x = 0;
    let mut total = 0;
    while x < 256 {
        total += pixel(x, y, limit);
        x += 1;
    }
    total
}

#[unsafe(no_mangle)]
pub extern "C" fn frame(limit: i32) -> i32 {
    let mut y = 0;
    let mut total = 0;
    while y < 160 {
        total += row(y, limit);
        y += 1;
    }
    total
}
