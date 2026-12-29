// Same domain as kernel.rs. Make integer wraparound explicit for both compilers.
#[unsafe(no_mangle)]
pub extern "C" fn pixel(x: i32, y: i32, limit: i32) -> i32 {
    let cx = x.wrapping_mul(52).wrapping_sub(9216);
    let cy = y.wrapping_mul(52).wrapping_sub(4160);
    let mut a: i32 = 0;
    let mut b: i32 = 0;
    let mut n: i32 = 0;
    while n < limit {
        let aa = a.wrapping_mul(a);
        let bb = b.wrapping_mul(b);
        if aa.wrapping_add(bb) > 67108864 { break; }
        b = (a.wrapping_mul(2).wrapping_mul(b) / 4096).wrapping_add(cy);
        a = (aa.wrapping_sub(bb) / 4096).wrapping_add(cx);
        n = n.wrapping_add(1);
    }
    n
}

#[unsafe(no_mangle)]
pub extern "C" fn row(y: i32, limit: i32) -> i32 {
    let mut x: i32 = 0;
    let mut total: i32 = 0;
    while x < 256 {
        total = total.wrapping_add(pixel(x, y, limit));
        x = x.wrapping_add(1);
    }
    total
}

#[unsafe(no_mangle)]
pub extern "C" fn frame(limit: i32) -> i32 {
    let mut y: i32 = 0;
    let mut total: i32 = 0;
    while y < 160 {
        total = total.wrapping_add(row(y, limit));
        y = y.wrapping_add(1);
    }
    total
}
