import copy
from flask import Flask, request, jsonify, render_template

from Project_data_loader import load_all
from Project_segment_tree import SegmentTree
from Project_hash_table import HashTable
from Project_yen import yen_k_shortest

app = Flask(__name__)

dates, values, seller_stats, graph, states = load_all()

# наши структуры поверх данных
st = SegmentTree(values)
ht = HashTable()
for sid, stats in seller_stats.items():
    ht.put(sid, stats)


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


if __name__ == "__main__":
    app.run(debug=True)