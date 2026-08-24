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
    elif payment_from is None:
        result = int(payment_to * COEFFICIENT_FOR_TOP_RANGE)
        return result
    else:
        result = int(payment_from * COEFFICIENT_FOR_LOW_RANGE)
        return result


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
            stat['vacancies_proceed'],
            stat['average_salary'],
        ])

    table = SingleTable(language_statistics, f'{title} Moscow')
    print(table.table)


def get_super_job_it_salary(query):
    endpoint = 'https://api.superjob.ru/2.0/vacancies'
    headers = {
        'X-Api-App-Id': API_KEY,
    }
    vacancies_data_list = []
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
        vacancies_data_list.extend(vacancies_data['objects'])
        if not vacancies_data['more']:
            vacancies_amount = vacancies_data['total']
            break

    salaries = []
    for vacancy in vacancies_data_list:
        salary = predict_salary(
            vacancy['payment_from'],
            vacancy['payment_to']
        )
        salaries.append(salary)

    return salaries, vacancies_amount


def get_habr_it_salary(query):
    endpoint = 'https://career.habr.com/api/frontend/vacancies'
    vacancies_data_list = []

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
        vacancies_data_list.extend(vacancies_data['list'])
        if page >= vacancies_data['meta']['totalPages']:
            vacancies_amount = vacancies_data['meta']['totalResults']
            break

    salaries = []
    for vacancy in vacancies_data_list:
        if vacancy['salary']['currency'] != 'rur':
            continue
        average_salary = predict_salary(
            vacancy['salary']['from'],
            vacancy['salary']['to']
        )
        salaries.append(average_salary)

    return salaries, vacancies_amount


def super_job_it_salaries_statistics():
    average_salaries = {}

    for language in LANGUAGES:
        salaries, vacancies_amount = get_super_job_it_salary(language)
        if not salaries:
            continue
        average_salary = int(statistics.mean(salaries))
        average_salaries[language] = {
            'average_salary': average_salary,
            'vacancies_found': vacancies_amount,
            'vacancies_proceed': len(salaries)
        }
    make_terminal_table(average_salaries, 'Super Job')


def habr_it_salaries_statistics():
    average_salaries = {}

    for language in LANGUAGES:
        salaries, amount = get_habr_it_salary(language)
        if salaries:
            average_salaries[language] = {
                'vacancies_found': amount,
                'vacancies_proceed': len(salaries),
                'average_salary': int(statistics.mean(salaries))
            }
    make_terminal_table(average_salaries, 'Habr')


def main():
    habr_it_salaries_statistics()
    super_job_it_salaries_statistics()


if __name__ == '__main__':
    main()
