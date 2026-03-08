import csv
from collections import deque
from pathlib import Path

DATASET_PATH = Path(__file__).resolve().parent / "data" / "social_small.csv"


def _find_users_file(csv_path):
    csv_path = Path(csv_path)
    if csv_path.name.endswith("_edges.csv"):
        candidate = csv_path.with_name(csv_path.name.replace("_edges.csv", "_users.csv"))
        if candidate.exists():
            return candidate
    candidate = csv_path.with_name(f"{csv_path.stem}_users.csv")
    if candidate.exists():
        return candidate
    return None


def load_graph(csv_path=DATASET_PATH):
    """Прочитать граф из CSV с рёбрами и, при наличии, из companion users-файла."""
    csv_path = Path(csv_path)
    graph = {}

    users_file = _find_users_file(csv_path)
    if users_file is not None:
        with users_file.open(encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue
                user = row[0].strip()
                if user:
                    graph.setdefault(user, [])

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.reader(f)
        for left, right in reader:
            left = left.strip()
            right = right.strip()
            if not left or not right:
                continue
            graph.setdefault(left, []).append(right)
            graph.setdefault(right, []).append(left)

    return graph


def people_in_network_radius(user, max_distance, csv_path=DATASET_PATH):
    """Вернуть dict[int, list[str]]: distance -> users на этом расстоянии."""
    graph = load_graph(csv_path)

    # Если юзера нет или глубина поиска кривая, то сразу выходим
    if user not in graph or max_distance <= 0:
        return {}

    result = {}
    visited = {user}
    queue = deque([(user, 0)])

    while queue:
        current_user, current_dist = queue.popleft()

        # Стартового юзера в счёт не берёь
        if current_dist > 0:
            result.setdefault(current_dist, []).append(current_user)

        # Идем вглубь только если не уперлись в лимит по расстоянию
        if current_dist < max_distance:
            for neighbor in graph[current_user]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, current_dist + 1))

    # Сортируем списки внутри каждого слоя
    for dist in result:
        result[dist].sort()

    return result


def recommend_people(user, max_distance=2, limit=5, csv_path=DATASET_PATH):
    """Вернуть кандидатов для знакомства в фиксированном формате."""
    graph = load_graph(csv_path)

    # Отсекаем невалидные входные данные
    if user not in graph or limit <= 0 or max_distance < 2:
        return []

    distances = {}
    visited = {user}
    queue = deque([(user, 0)])

    # Обходим граф и собираем дистанции до всех, до кого дотянемся
    while queue:
        current_user, current_dist = queue.popleft()
        distances[current_user] = current_dist

        if current_dist < max_distance:
            for neighbor in graph[current_user]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, current_dist + 1))

    # Превращаем друзей юзера в множество, чтобы потом искать пересечения
    user_friends = set(graph[user])
    candidates = []

    for candidate, dist in distances.items():
        # Берем только тех, кто находится на расстоянии 2 и дальше
        if 2 <= dist <= max_distance:
            candidate_friends = set(graph[candidate])
            mutual_friends_count = len(user_friends.intersection(candidate_friends))

            candidates.append({
                "user": candidate,
                "distance": dist,
                "mutual_friends": mutual_friends_count
            })
    #Сортировка по дистанцииб общим друзьям и имени
    candidates.sort(key=lambda x: (x["distance"], -x["mutual_friends"], x["user"]))

    # Отдаем только топ-N кандидатов
    return candidates[:limit]
