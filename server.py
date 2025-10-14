import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

data_file="tasks.json"
# verifier si un fichier json existe sinon il le cree
if not os.path.exists(data_file):
    with open(data_file,"w") as f:
        json.dump([], f)

# ecrire dans un fichier json
def write_tasks(tasks):
    with open(data_file,"w") as f:
        json.dump(tasks,f,indent=2)



# lire d'un fichier json
def read_tasks():
    with open(data_file,"r") as f:
        return json.load(f)
    
# SERVEUR HTTP de base 
class TodoHandler(BaseHTTPRequestHandler):
    def _set_headers(self, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self):
        self._set_headers(204)
#lire toutes les taches(Get)

    def do_GET(self):
        if self.path == "/tasks":
            tasks = read_tasks()
            self._set_headers(200)
            self.wfile.write(json.dumps(tasks).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"message": "Route non trouvée"}).encode())

#creer une tache(Post)
    def do_POST(self):
        if self.path == "/tasks":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body)

            tasks = read_tasks()
            new_task = {
                "id": len(tasks) + 1,
                "title": data.get("title", ""),
                "completed": False
            }
            tasks.append(new_task)
            write_tasks(tasks)

            self._set_headers(201)
            self.wfile.write(json.dumps(new_task).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"message": "Route non trouvée"}).encode())

#modifier ne tache(Put)
    def do_PUT(self):
        if self.path.startswith("/tasks/"):
            task_id = int(self.path.split("/")[-1])
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body)

            tasks = read_tasks()
            for task in tasks:
                if task["id"] == task_id:
                    task.update(data)
                    write_tasks(tasks)
                    self._set_headers(200)
                    self.wfile.write(json.dumps(task).encode())
                    return

            self._set_headers(404)
            self.wfile.write(json.dumps({"message": "Tâche non trouvée"}).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"message": "Route non trouvée"}).encode())

#supprimer une tache(Delete)
    def do_DELETE(self):
        if self.path.startswith("/tasks/"):
            task_id = int(self.path.split("/")[-1])
            tasks = read_tasks()
            tasks = [t for t in tasks if t["id"] != task_id]
            write_tasks(tasks)

            self._set_headers(200)
            self.wfile.write(json.dumps({"message": "Tâche supprimée"}).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"message": "Route non trouvée"}).encode())
#lancement du serveur 
if __name__ == "__main__":
    port = 8000
    server = HTTPServer(("localhost", port), TodoHandler)
    print(f"🚀 Serveur Python lancé sur http://localhost:{port}")
    server.serve_forever()


