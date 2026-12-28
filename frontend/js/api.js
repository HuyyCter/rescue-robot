async function request(url, options) {
    const res = await fetch(url, options);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi không xác định");
    return data;
}

export function fetchAlgorithms() {
    return request("/api/algorithms");
}

/** Đổi robot sang đúng tên trường của hợp đồng dữ liệu (snake_case) rồi gửi lên. */
export function runAlgorithm(algorithm, grid, robots, hazard) {
    return request("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            algorithm,
            grid,
            robots: robots.map((r) => ({
                id: r.id,
                start: r.start,
                battery: r.battery,
                can_enter_hazard: r.canEnterHazard,
            })),
            hazard,
        }),
    });
}