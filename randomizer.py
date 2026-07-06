import streamlit as st
import random

# Настройки страницы
st.set_page_config(
    page_title="Баловство", 
    page_icon="🎲",
    layout="centered"
)

# CSS-стилизация
page_bg_color = """
<style>
body {
    background-color: #f0f8ff; /* Light blue */
}
div.stButton > button:first-child {
    background-color: #4682B4;
    color: white;
    border-radius: 10px;
    height: 3em;
    font-weight: bold;
}
[data-testid="stExpander"] div[role="button"] {
    background-color: #E6F3FF;
    padding: 15px;
    border-radius: 10px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
</style>
"""
st.markdown(page_bg_color, unsafe_allow_html=True)

# Инициализация состояния
if 'history' not in st.session_state:
    st.session_state.history = []
if 'all_generated_numbers' not in st.session_state:
    st.session_state.all_generated_numbers = set()

# Кнопка сброса сессии
col1, col2 = st.columns([1, 3])
with col1:
    if st.button("🔄 Начать новую сессию"):
        st.session_state.history = []
        st.session_state.all_generated_numbers.clear()
        st.success("История очищена! Интервал сброшен.")

st.title("🎲 Баловство")
st.write("Генератор случайных чисел с историей выпадений.")

# Блок ввода данных
interval_col1, interval_col2 = st.columns(2)
with interval_col1:
    min_val = st.number_input(
        "Минимальное число:", 
        value=1, 
        step=1,
        key="input_min"
    )
with interval_col2:
    max_val = st.number_input(
        "Максимальное число:", 
        value=2000, 
        step=1,
        key="input_max"
    )

num_count = st.number_input("Сколько чисел сгенерировать?", min_value=1, value=5, step=1)

st.divider()
st.subheader("Настройки повторов 📋")

# Независимые галочки
col_a, col_b = st.columns(2)
with col_a:
    allow_duplicates_in_set = st.checkbox("✅ Повтор внутри одного набора", value=False)
with col_b:
    global_unique_mode = st.checkbox("⛔️ Строгая уникальность везде", value=False)

generate_btn = st.button("Сгенерировать 🚀")

# Основная логика генерации
if generate_btn:
    try:
        # Проверка границ
        if int(min_val) >= int(max_val):
            raise ValueError("Минимальное число должно быть строго меньше максимального.")

        range_size = int(max_val) - int(min_val) + 1

        # Проверка на исчерпание диапазона
        if global_unique_mode:
            available_slots = range_size - len(st.session_state.all_generated_numbers)

            if available_slots <= 0:
                raise RuntimeError("как то многовато вы хотите, у меня столько уже нету")

            if int(num_count) > available_slots:
                raise RuntimeError(f"Свободно осталось всего {available_slots} уникальных чисел из этого диапазона.")

        # Генерация чисел
        new_results = []
        temp_session_pool = set()

        for _ in range(int(num_count)):
            # Если дубли внутри набора запрещены, проверяем временный пул
            if not allow_duplicates_in_set and len(temp_session_pool) == range_size:
                break  # Нет места для уникальных чисел в наборе

            while True:
                candidate = random.randint(int(min_val), int(max_val))

                # Проверка глобальной уникальности
                if global_unique_mode and candidate in st.session_state.all_generated_numbers:
                    continue

                # Проверка локальной уникальности (внутри набора)
                if not allow_duplicates_in_set and candidate in temp_session_pool:
                    continue

                # Число подошло
                new_results.append(candidate)
                temp_session_pool.add(candidate)
                if global_unique_mode:
                    st.session_state.all_generated_numbers.add(candidate)
                break

        # Запись в историю
        if new_results:
            st.session_state.history.append({
                'set': sorted(new_results),
                'timestamp': f"Генерация #{len(st.session_state.history) + 1}"
            })

    except Exception as ex:
        st.error(str(ex))

# Отображение результатов
if st.session_state.history:
    st.subheader("📜 История текущей сессии:")
    
    for record in reversed(st.session_state.history):
        result_str = ", ".join(map(str, record['set']))
        st.info(f"**{record['timestamp']}**: {result_str}")

    total_drawn = sum(len(rec['set']) for rec in st.session_state.history)
    unique_count = len(st.session_state.all_generated_numbers)
    
    st.caption(f"👾 Всего сгенерировано чисел: **{total_drawn}** | Из них уникальных во всей сессии: **{unique_count}**")
