from flask import Flask, render_template, request, jsonify
import os
import json
import statistics

app = Flask(__name__)

# Путь к файлу хранения данных (для Vercel используем /tmp)
DATA_FILE = '/tmp/user_data.json' if 'VERCEL' in os.environ else 'user_data.json'

def load_data():
    """Загружает данные из JSON"""
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    """Сохраняет данные в JSON"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка сохранения: {e}")

def predict_wellbeing(history):
    """AI-логика (сложная аналитика)"""
    # Рассчитываем среднее значение за последние 3 дня
    recent = history[-3:] if len(history) >= 3 else history
    recent_avg = statistics.mean(recent) if recent else 0
    
    # Рассчитываем долгосрочную среднюю (последние 14-30 дней)
    long_term = history[-14:] if len(history) >= 14 else history
    long_term_avg = statistics.mean(long_term) if long_term else 0

    if not history or len(history) < 5:
        return {
            "status": "info",
            "message": "Собираем данные... Заполните форму еще несколько дней",
            "score": round(recent_avg, 2)
        }

    # Главная формула предсказания срыва
    if recent_avg < (long_term_avg * 0.6):
        return {
            "status": "danger",
            "message": "⚠️ ВНИМАНИЕ! AI прогнозирует эмоциональный срыв в ближайшие 7 дней. Рекомендуем взять 2 выходных, сменить обстановку или обратиться к психологу.",
            "score": round(recent_avg, 2)
        }
    elif recent_avg < (long_term_avg * 0.8):
        return {
            "status": "warning",
            "message": "📉 Наблюдается спад активности. Рекомендуем снизить нагрузку на 20% на этой неделе.",
            "score": round(recent_avg, 2)
        }
    else:
        return {
            "status": "success",
            "message": "✅ Ваше ментальное состояние стабильно. Продолжайте в том же духе!",
            "score": round(recent_avg, 2)
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    # Демонстрация B2B-версии для инвесторов (искусственные данные компании)
    employees = [
        {"name": "Анна С.", "department": "Маркетинг", "score": 8.5, "status": "ОК"},
        {"name": "Дмитрий К.", "department": "Разработка", "score": 4.2, "status": "⚡ КРИТИЧНО!"},
        {"name": "Елена П.", "department": "Дизайн", "score": 6.1, "status": "📉 Спад"},
        {"name": "Максим Р.", "department": "Support", "score": 7.8, "status": "ОК"},
    ]
    return render_template('dashboard.html', employees=employees)

@app.route('/api/health_check', methods=['POST'])
def api_health_check():
    data = request.json
    session_id = data.get('session_id', 'default_user')
    
    sleep = float(data.get('sleep', 5))
    stress = float(data.get('stress', 5))
    tasks = float(data.get('tasks', 5))
    
    # Математическая формула оценки состояния (от 0 до 10)
    score = (sleep * 0.5) + ((10 - stress) * 0.3) + (min(tasks, 10) * 0.2)
    
    # Сохраняем в базу данных (JSON)
    user_data = load_data()
    if session_id not in user_data:
        user_data[session_id] = []
    user_data[session_id].append(score)
    save_data(user_data)
    
    # Запускаем AI-прогноз
    prediction = predict_wellbeing(user_data[session_id])
    
    return jsonify({
        "message": prediction["message"],
        "status": prediction["status"],
        "score": prediction["score"]
    })

if __name__ == '__main__':
    app.run(debug=True)