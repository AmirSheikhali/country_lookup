"""A program for looking up a country's name and capital from a country code."""

import country_api

def main():
    while True:
        code = input('Enter country code (alpha-2 or alpha-3) or press enter to quit ').strip()
        if code == '':
            break
        if not code.isalpha() or len(code) not in (2, 3):
            print('Please enter a 2- or 3-letter alphabetic country code.')
            continue

        found, name, capitals, error = country_api.get_country_info(code)

        if found:
            capitals_str = ', '.join(capitals) if capitals else 'N/A'
            print(f'{code.upper()} is the country code for {name} — Capital: {capitals_str}')
        elif not found and not error:
            print('No country found for that code')
        else:
            print(f'Error fetching data: {error}')

if __name__ == '__main__':
    main()
