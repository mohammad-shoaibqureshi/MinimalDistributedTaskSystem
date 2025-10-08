import threading
from datetime import datetime
from time import sleep
import hashlib



class Task:
    def __init__(self, id, payload):
        self.id = id
        self.payload = payload
        self.status = "PENDING"
    def __repr__(self):
        return f"TaskID = {self.id}\nPayLoad = {self.payload}\nStatus = {self.status}"
    
class TaskQueue:
    def __init__(self):
        self.lock = threading.Lock()
        self.tasks = []
    def add_task(self, task):
        with self.lock:    
            self.tasks.append(task)
            task.status = "PENDING"
            time = str(datetime.now())
            filename = f"{time}.txt"
            with open(filename.replace(':', '-'), 'a') as f:
                f.write(f"({task.payload}) is {task.status}\n")
            return task
    def get_task(self):
        with self.lock:
            for task in self.tasks:
                if task.status == "PENDING":
                    task.status = "IN_PROGRESS"
                    time = str(datetime.now())
                    filename = f"{time}.txt"
                    with open(filename.replace(':', '-'), 'a') as f:
                        f.write(f"({task.payload}) is {task.status}\n")
                    return task
    def mark_done(self, task_id):
        with self.lock:
            for task in self.tasks:
                if task.id == task_id and task.status == "IN_PROGRESS":
                    task.status = "DONE"
                    time = str(datetime.now())
                    filename = f"{time}.txt"
                    with open(filename.replace(':', '-'), 'a') as f:
                        f.write(f"({task.payload}) is {task.status}\n")
                    return task

queue = TaskQueue()
t1 = Task(1, "Send Email")
t2 = Task(2, "Generate Report")
t3 = Task(3, "Backup DB")

tasks = [t1, t2, t3]

# for i in tasks:
#     queue.add_task(i)
# all_done = False
# while not all_done:
#     all_done = True
#     for task in tasks:
#         if task.status == "PENDING":
#             queue.get_task()      
#         if task.status == "IN_PROGRESS":
#             queue.mark_done(task.id)  
#         if task.status != "DONE":
#             all_done = False

            
class ThreadPool:
    def __init__(self, no_of_workers, task_queue):
        self.workers = no_of_workers
        self.workers_thread = []
        self.shutdown_flag = threading.Event()
        self.queue = task_queue
    def submit(self, task):
        self.queue.add_task(task)
    def _worker(self):
        while not self.shutdown_flag.is_set():
            task = self.queue.get_task()
            if task is None:
                sleep(1)
                continue
            hash_result = hashlib.sha256(task.payload.encode()).hexdigest()
            print(f"({task.payload}) processed. SHA256: {hash_result}")
            self.queue.mark_done(task.id)
    def start(self):
        for _ in range(self.workers):
            t = threading.Thread(target=self._worker)
            t.start()
            self.workers_thread.append(t)
    def shutdown(self):
        self.shutdown_flag.set()
        for t in self.workers_thread:
            t.join()
    
  
# pool = ThreadPool(3, queue)
# pool.start()
# tasks = [Task(i, i.payload) for i in tasks]
# submit_threads = []
# for task in tasks:
#     t = threading.Thread(target=lambda tsk: pool.submit(tsk), args=(task,))
#     t.start()
#     submit_threads.append(t)
# for t in submit_threads:
#     t.join()
# sleep(3)
# pool.shutdown()
all_done = all(task.status == "DONE" for task in tasks)
processed_once = len(set(t.id for t in tasks)) == len(tasks)
print("All tasks DONE:", all_done)
print("All tasks processed once:", processed_once)