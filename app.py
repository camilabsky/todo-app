from flask import Flask, request, jsonify
from database import get_db
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route("/", methods=["GET"])
def index():
    return jsonify({"message": "Todo API funcionando!", "version": "1.0.0"})


@app.route("/tasks", methods=["GET"])
def get_tasks():
    """Lista todas as tarefas."""
    db = get_db()
    response = db.table("tasks").select("*").order("created_at", desc=True).execute()
    return jsonify(response.data), 200


@app.route("/tasks", methods=["POST"])
def create_task():
    """Cria uma nova tarefa."""
    body = request.get_json()

    if not body or not body.get("title"):
        return jsonify({"error": "O campo 'title' é obrigatório."}), 400

    task = {
        "title": body["title"],
        "description": body.get("description", ""),
        "completed": False,
    }

    db = get_db()
    response = db.table("tasks").insert(task).execute()
    return jsonify(response.data[0]), 201


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Atualiza o status de uma tarefa (concluída ou não)."""
    body = request.get_json()

    if body is None:
        return jsonify({"error": "Body JSON inválido."}), 400

    updates = {}
    if "completed" in body:
        updates["completed"] = body["completed"]
    if "title" in body:
        updates["title"] = body["title"]
    if "description" in body:
        updates["description"] = body["description"]

    if not updates:
        return jsonify({"error": "Nenhum campo válido para atualizar."}), 400

    db = get_db()
    response = (
        db.table("tasks").update(updates).eq("id", task_id).execute()
    )

    if not response.data:
        return jsonify({"error": "Tarefa não encontrada."}), 404

    return jsonify(response.data[0]), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Deleta uma tarefa pelo ID."""
    db = get_db()
    response = db.table("tasks").delete().eq("id", task_id).execute()

    if not response.data:
        return jsonify({"error": "Tarefa não encontrada."}), 404

    return jsonify({"message": "Tarefa deletada com sucesso."}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
