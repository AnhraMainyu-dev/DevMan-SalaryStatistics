import requests
import statistics
from itertools import count
from terminaltables import SingleTable
from decouple import config


API_KEY = config('API_KEY')
LANGUAGES = ['Python', 'Java', 'Ruby', 'C#', 'C++', 'Javascript', 'PHP']
COEFFICIENT_FOR_TOP_RANGE = 0.8
COEFFICIENT_FOR_LOW_RANGE = 1.2


def predict_salary(payment_from, payment_to):
    if payment_from and payment_to:
        medium = int((payment_from + payment_to) / 2)
        return medium
    elif payment_from:
        return int(payment_from * COEFFICIENT_FOR_LOW_RANGE)
    elif payment_to:
        return int(payment_to * COEFFICIENT_FOR_TOP_RANGE)
    return None


def make_terminal_table(stata, title):
    language_statistics = [[
        'Язык программирования',
        'Вакансий найдено',
        'Вакансий обработано',
        'Средняя зарплата',
    ]]

    for language, stat in stata.items():
        language_statistics.append([
            language,
            stat['vacancies_found'],
            stat['vacancies_processed'],
            stat['average_salary'],
        ])

    table = SingleTable(language_statistics, f'{title} Moscow')
    return table.table


def get_super_job_it_salaries(query):
    endpoint = 'https://api.superjob.ru/2.0/vacancies'
    headers = {
        'X-Api-App-Id': API_KEY,
    }
    vacancies = []
    for page in count(0):
        params = {
            'keyword': query,
            'no_agreement': 1,
            'page': page,
            'town': 'Москва'
        }
        response = requests.get(endpoint, headers=headers, params=params)
        response.raise_for_status()
        vacancies_data = response.json()
        vacancies.extend(vacancies_data['objects'])
        if not vacancies_data['more']:
            vacancies_amount = vacancies_data['total']
            break

    salaries = []
    for vacancy in vacancies:
        average_salary = predict_salary(
            vacancy['payment_from'],
            vacancy['payment_to']
        )
        if average_salary:
            salaries.append(average_salary)
        salaries.append(average_salary)

    return salaries, vacancies_amount


def get_habr_it_salaries(query):
    endpoint = 'https://career.habr.com/api/frontend/vacancies'
    vacancies = []

    for page in count(1):
        params = {
            'q': query,
            'with_salary': 'true',
            'currency': 'rur',
            'page': page,
            'per_page': '50',
            'locations[]': 'c_678'
        }
        response = requests.get(endpoint, params=params)
        response.raise_for_status()
        vacancies_data = response.json()
        vacancies.extend(vacancies_data['list'])
        if page >= vacancies_data['meta']['totalPages']:
            vacancies_amount = vacancies_data['meta']['totalResults']
            break

    salaries = []
    for vacancy in vacancies:
        if vacancy['salary']['currency'] != 'rur':
            continue
        average_salary = predict_salary(
            vacancy['salary']['from'],
            vacancy['salary']['to']
        )
        if average_salary:
            salaries.append(average_salary)
        salaries.append(average_salary)

    return salaries, vacancies_amount


def get_super_job_it_salaries_statistics():
    average_salaries = {}

    for language in LANGUAGES:
        salaries, vacancies_amount = get_super_job_it_salaries(language)
        if not salaries:
            continue
        average_salary = int(statistics.mean(salaries))
        average_salaries[language] = {
            'average_salary': average_salary,
            'vacancies_found': vacancies_amount,
            'vacancies_processed': len(salaries)
        }

    return average_salaries


def get_habr_it_salaries_statistics():
    average_salaries = {}

    for language in LANGUAGES:
        salaries, amount = get_habr_it_salaries(language)
        if salaries:
            average_salaries[language] = {
                'vacancies_found': amount,
                'vacancies_processed': len(salaries),
                'average_salary': int(statistics.mean(salaries))
            }

    return average_salaries


def main():
    habr_statistics = get_habr_it_salaries_statistics()
    print(make_terminal_table(habr_statistics, 'Habr'))
    super_job_statistics = get_super_job_it_salaries_statistics()
    print(make_terminal_table(super_job_statistics, 'Super Job'))


if __name__ == '__main__':
    main()
