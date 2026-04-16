from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///weights.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)




# The Database Model
class WeightEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    weight = db.Column(db.Float, nullable=False)
    date_recorded = db.Column(db.String(10), nullable=False)



# The Home Page (Shows the list of weights)
@app.route('/')
def home():
    # 1. Get today's date in the exact format HTML expects (YYYY-MM-DD)
    today_str = datetime.utcnow().strftime('%Y-%m-%d')

    # This grabs all entries from the database, sorted by date
    entries = WeightEntry.query.order_by(WeightEntry.date_recorded.desc()).all()
    return render_template('index.html', entries=entries, today=today_str)



# The "Add" Logic (Saves the weight)
@app.route('/add', methods=['POST'])
def add_weight():
    # 1. Get the weight from the HTML form
    weight_val = request.form.get('weight_value')
    date_val = request.form.get('date_value')  # New date value from the form
    existing_entry = WeightEntry.query.filter_by(date_recorded=date_val).first()

    if existing_entry:
        existing_entry.weight = weight_val
    else:
        # 3. CREATE: If not found, make a brand new record
        new_entry = WeightEntry(weight=weight_val, date_recorded=date_val)
        db.session.add(new_entry)
    
    # 2. Create a new entry object
    new_entry = WeightEntry(weight=float(weight_val), date_recorded=date_val)
    
    db.session.commit()
    
    # 4. Send the user back to the home page
    return redirect('/')





@app.route('/delete_all')
def delete_all_entries():
    with app.app_context():
        db.session.query(WeightEntry).delete();
        db.session.commit()
    return redirect('/')




if __name__ == '__main__':
    app.run(debug=True)