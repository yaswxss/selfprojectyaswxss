import copy
from flask import Flask, request, jsonify, render_template

from Project_data_loader import load_all
from Project_segment_tree import SegmentTree
from Project_hash_table import HashTable
from Project_yen import yen_k_shortest
from Project_bootstrap import bootstrap_mean, bootstrap_sum
from Project_minhashLSH import MinHash, LSH

app = Flask(__name__)

(
    dates,
    values,
    seller_stats,
    graph,
    states,
    seller_items,
    delivery_values,
) = load_all()

# наши структуры поверх данных
st = SegmentTree(values)
ht = HashTable()
for sid, stats in seller_stats.items():
    ht.put(sid, stats)

# MinHash + LSH по категориям товаров продавцов
mh = MinHash(num_perm=64)
seller_sigs = {sid: mh.signature(items) for sid, items in seller_items.items()}
lsh = LSH(num_perm=64, bands=16)
for sid, sig in seller_sigs.items():
    lsh.add(sid, sig)


@app.route("/")
def index():
    return render_template("index.html", states=states, n_days=len(dates))


@app.route("/api/revenue")
def revenue():
    try:
        a = int(request.args.get("start", 0))
        b = int(request.args.get("end", len(values)))
    except ValueError:
        return jsonify({"error": "start/end должны быть числами"}), 400
    if a < 0 or b > len(values) or a >= b:
        return jsonify({"error": "некорректный диапазон"}), 400
    return jsonify({
        "total": round(st.query(a, b), 2),
        "from": str(dates[a]),
        "to": str(dates[b - 1]),
    })


@app.route("/api/seller/<seller_id>")
def seller(seller_id):
    data = ht.get(seller_id)
    if data is None:
        return jsonify({"error": "не найден"}), 404
    return jsonify({"seller_id": seller_id, **data})


@app.route("/api/paths")
def paths():
    src = request.args.get("from")
    dst = request.args.get("to")
    try:
        k = int(request.args.get("k", 3))
    except ValueError:
        k = 3

    if src not in graph:
        return jsonify({"error": f"нет рёбер из {src}"}), 400
    if dst not in states:
        return jsonify({"error": f"неизвестный штат {dst}"}), 400

    g = copy.deepcopy(graph)
    result = yen_k_shortest(g, src, dst, K=k)
    return jsonify({
        "paths": [{"path": p, "days": round(d, 2)} for d, p in result]
    })


@app.route("/api/bootstrap/revenue")
def bootstrap_revenue():
    try:
        n_boot = int(request.args.get("n_boot", 1000))
        alpha = float(request.args.get("alpha", 0.05))
    except ValueError:
        return jsonify({"error": "n_boot/alpha должны быть числами"}), 400
    if not (0 < alpha < 1):
        return jsonify({"error": "alpha должно быть в (0,1)"}), 400
    point, lo, hi = bootstrap_sum(values, n_boot=n_boot, alpha=alpha)
    return jsonify({
        "metric": "total_revenue",
        "point": round(point, 2),
        "ci_low": round(lo, 2),
        "ci_high": round(hi, 2),
        "n_boot": n_boot,
        "alpha": alpha,
    })


@app.route("/api/bootstrap/delivery")
def bootstrap_delivery():
    try:
        n_boot = int(request.args.get("n_boot", 1000))
        alpha = float(request.args.get("alpha", 0.05))
    except ValueError:
        return jsonify({"error": "n_boot/alpha должны быть числами"}), 400
    if not (0 < alpha < 1):
        return jsonify({"error": "alpha должно быть в (0,1)"}), 400
    point, lo, hi = bootstrap_mean(delivery_values, n_boot=n_boot, alpha=alpha)
    return jsonify({
        "metric": "avg_delivery_days",
        "point": round(point, 2),
        "ci_low": round(lo, 2),
        "ci_high": round(hi, 2),
        "n_boot": n_boot,
        "alpha": alpha,
    })


@app.route("/api/similar/<seller_id>")
def similar(seller_id):
    sig = seller_sigs.get(seller_id)
    if sig is None:
        return jsonify({"error": "не найден"}), 404
    try:
        top = int(request.args.get("top", 5))
    except ValueError:
        top = 5

    cands = lsh.candidates(sig) - {seller_id}
    scored = []
    for other in cands:
        j = LSH.jaccard(sig, seller_sigs[other])
        if j > 0:
            scored.append({"seller_id": other, "jaccard": round(j, 3)})
    scored.sort(key=lambda x: -x["jaccard"])
    return jsonify({"seller_id": seller_id, "similar": scored[:top]})


if __name__ == "__main__":
    app.run(debug=True)