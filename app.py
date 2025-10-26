from flask import Flask, render_template, request, redirect, url_for, session
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from datetime import datetime, timedelta

app = Flask(__name__)
Scss(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database_v3.db'
db = SQLAlchemy(app)

class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(100), nullable=False)
    complate = db.Column (db.Integer, default=0)
    created = db.Column (db.DateTime, default=datetime.utcnow)
    complated_at = db.Column (db.DateTime, nullable=True)
    note = db.Column (db.String(100), nullable=True)

    def __repr__(self) -> str:
        return f"<MyTask id={self.id}>"

#Home Page
@app.route("/", methods=['GET', 'POST'])
def index():
    #add Task
    if request.method == "POST":
        current_task = request.form['content']
        new_task = MyTask(content=current_task)
        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print(f"Error occur: {e}")
            return f"Error occur: {e}"
    #see all current task
    else:
        tasks = MyTask.query.filter_by(complate=0).order_by(MyTask.created).all()
        complated_tasks = MyTask.query.filter_by(complate=1).order_by(MyTask.complated_at.desc()).all()
        return render_template("index.html", tasks=tasks, complated_tasks=complated_tasks)


#delete item
@app.route("/delete/<int:id>")
def delete(id:int):
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    except Exception as e:
        print(f"Error occur: {e}")

#edit item
@app.route("/edit/<int:id>", methods=['GET', 'POST'])
def edit(id:int):
    task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        task.content = request.form['content']
        try:
            db.session.commit()
            return redirect("/")
        except Exception as e:
            print(f"Error occur: {e}")
    else:
        return render_template('edit.html', task=task)


@app.route("/complated/<int:id>", methods=['GET', 'POST'])
def complated(id:int):
    task = MyTask.query.get_or_404(id)
    if task.complate:
        task.complate = 0
        task.complated_at = None
    else:
        task.complate = 1
        task.complated_at = datetime.utcnow()
    db.session.commit()
    return redirect("/")

@app.route("/addNote/<int:id>", methods=['GET', 'POST'])
def add_note(id:int):
    task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        note_text = request.form.get('noteText', '').strip()
        task.note = note_text
        try:
            db.session.commit()
            return redirect(url_for('index'))
        except Exception as e:
            print(f"Error occur: {e}")
            return f"Error occur: {e}"
    else:
        return render_template('add_note.html', task=task)



if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)