# Unified Lab App

Проект приведен к единой структуре с декомпозицией по алгоритмам.

## Структура

- `main.py` - основной и рекомендуемый вход в приложение
- `app/main.py` - альтернативный лаунчер (можно не использовать)
- `app/algorithms/correlation_regression_intervals.py` - корреляция, линейная регрессия, интервалы
- `app/algorithms/one_r.py` - алгоритм 1R
- `app/algorithms/naive_bayes.py` - алгоритм Naive Bayes
- `app/algorithms/kmeans.py` - алгоритм K-Means + метод локтя
- `app/algorithms/apriori.py` - алгоритм Apriori
- `examples` - xls файлы с данными для использования

## Запуск

Рекомендуемый запуск:

```powershell
python main.py
```

Откроется общее окно, из которого можно запускать каждый алгоритм отдельно.

Альтернативно (даёт тот же результат):

```powershell
python app/main.py
```

## Зависимости

```powershell
pip install -r app/requirements.txt
```

## Примечание

Декомпозиция выполнена на уровне структуры и файлов: алгоритмы вынесены в отдельные модули внутри `app/algorithms`, а запуск объединен через общий `main.py`.
