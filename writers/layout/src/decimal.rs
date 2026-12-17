//! The binary64 number nearest a decimal, ties to even, as `parse_number`
//! of 0.6.x gives it: exact big-integer arithmetic on limbs of 32 bits held in
//! `i64`, so it needs nothing beyond `i64`, `f64`, lists and loops.
//!
//! A decimal `digits × 10^exp10` becomes the quotient `num / den` of two big
//! integers. Shifting one of them leaves a quotient `q` of 55 or 56 bits and a
//! remainder; `q` is rounded at the last bit binary64 keeps (52 bits after the
//! leading one, or at 2^-1074 below the normal range), the remainder breaking
//! ties, and scaled by powers of two, which is exact.

/// A big integer: 32-bit limbs, least significant first, no high zero limb.
fn trim(a: Vec<i64>) -> Vec<i64> {
    let mut n = a.len() as i64;
    while n > 0 && a[(n - 1) as usize] == 0 {
        n -= 1;
    }
    let mut out = Vec::new();
    for i in 0..n {
        out.push(a[i as usize]);
    }
    out
}

/// `a * m + add` for `0 <= m, add < 2^31`.
fn mul_add(a: &[i64], m: i64, add: i64) -> Vec<i64> {
    let mut out = Vec::new();
    let mut carry = add;
    for x in a {
        let t = *x * m + carry;
        out.push(t & 4294967295);
        carry = t >> 32;
    }
    while carry > 0 {
        out.push(carry & 4294967295);
        carry >>= 32;
    }
    trim(out)
}

/// `a * 2^bits`.
fn shl(a: &[i64], bits: i64) -> Vec<i64> {
    let mut out = Vec::new();
    for _ in 0..bits / 32 {
        out.push(0);
    }
    let r = bits % 32;
    if r == 0 {
        for x in a {
            out.push(*x);
        }
        return trim(out);
    }
    let mut carry = 0;
    for x in a {
        out.push(((*x << r) & 4294967295) | carry);
        carry = *x >> (32 - r);
    }
    out.push(carry);
    trim(out)
}

/// -1, 0 or 1 as `a` is below, equal to or above `b`.
fn compare(a: &[i64], b: &[i64]) -> i64 {
    let n = a.len() as i64;
    let m = b.len() as i64;
    if n != m {
        return if n < m { -1 } else { 1 };
    }
    let mut i = n - 1;
    while i >= 0 {
        let x = a[i as usize];
        let y = b[i as usize];
        if x != y {
            return if x < y { -1 } else { 1 };
        }
        i -= 1;
    }
    0
}

/// `a - b` for `a >= b`.
fn sub(a: &[i64], b: &[i64]) -> Vec<i64> {
    let mut out = Vec::new();
    let mut borrow = 0;
    let n = a.len() as i64;
    let m = b.len() as i64;
    for i in 0..n {
        let y = if i < m { b[i as usize] } else { 0 };
        let mut t = a[i as usize] - y - borrow;
        if t < 0 {
            t += 4294967296;
            borrow = 1;
        } else {
            borrow = 0;
        }
        out.push(t);
    }
    trim(out)
}

/// The number of bits of `a`.
fn bit_length(a: &[i64]) -> i64 {
    let n = a.len() as i64;
    if n == 0 {
        return 0;
    }
    let mut top = a[(n - 1) as usize];
    let mut bits = 0;
    while top > 0 {
        bits += 1;
        top >>= 1;
    }
    (n - 1) * 32 + bits
}

/// `a * 10^k`.
fn times_power_of_ten(a: &[i64], k: i64) -> Vec<i64> {
    let mut p = a.to_vec();
    let mut left = k;
    while left >= 9 {
        p = mul_add(&p, 1000000000, 0);
        left -= 9;
    }
    while left > 0 {
        p = mul_add(&p, 10, 0);
        left -= 1;
    }
    p
}

/// The result of [`nearest`]: absent beyond the binary64 range.
#[derive(Clone, Debug, PartialEq)]
pub struct Nearest {
    pub present: bool,
    pub value: f64,
}

/// The binary64 number nearest `digits × 10^exp10` (digits 0 to 9, most
/// significant first), ties to even; absent when it exceeds the largest
/// finite binary64 number.
pub fn nearest(digits: &[i64], exp10: i64) -> Nearest {
    let mut first = 0;
    let n = digits.len() as i64;
    while first < n && digits[first as usize] == 0 {
        first += 1;
    }
    let mut last = n;
    let mut e = exp10;
    while last > first && digits[(last - 1) as usize] == 0 {
        last -= 1;
        e += 1;
    }
    if first == last {
        return Nearest {
            present: true,
            value: 0.0,
        };
    }
    let significant = last - first;
    if significant + e > 310 {
        return Nearest {
            present: false,
            value: 0.0,
        };
    }
    if significant + e < -330 {
        return Nearest {
            present: true,
            value: 0.0,
        };
    }
    let mut num = Vec::new();
    for i in first..last {
        num = mul_add(&num, 10, digits[i as usize]);
    }
    let mut den = vec![1];
    if e >= 0 {
        num = times_power_of_ten(&num, e);
    } else {
        den = times_power_of_ten(&den, -e);
    }
    let s = 55 - (bit_length(&num) - bit_length(&den));
    if s >= 0 {
        num = shl(&num, s);
    } else {
        den = shl(&den, -s);
    }
    let mut q: i64 = 0;
    let mut bit = 56;
    while bit >= 0 {
        let t = shl(&den, bit);
        if compare(&t, &num) <= 0 {
            num = sub(&num, &t);
            q |= 1 << bit;
        }
        bit -= 1;
    }
    let sticky = !num.is_empty();
    let mut b = 0;
    let mut top = q;
    while top > 0 {
        b += 1;
        top >>= 1;
    }
    let mut drop = b - 53;
    if s - 1074 > drop {
        drop = s - 1074;
    }
    if drop > b {
        return Nearest {
            present: true,
            value: 0.0,
        };
    }
    let mut kept = q >> drop;
    let low = q & ((1 << drop) - 1);
    let half = 1 << (drop - 1);
    if low > half || (low == half && (sticky || (kept & 1) == 1)) {
        kept += 1;
    }
    let mut v = kept as f64;
    let mut k = drop - s;
    while k > 0 {
        v *= 2.0;
        if v > 1.7976931348623157e308 {
            return Nearest {
                present: false,
                value: 0.0,
            };
        }
        k -= 1;
    }
    while k < 0 {
        v *= 0.5;
        k += 1;
    }
    Nearest {
        present: true,
        value: v,
    }
}
