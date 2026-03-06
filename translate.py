import requests


def translate_text(text, target_lang='en'):
    try:
        url = f"https://api.mymemory.translated.net/get"

        params = {
            'q': text,
            'langpair': f'auto|{target_lang}'
        }

        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data.get('responseStatus') == 200:
            translation = data['responseData']['translatedText']
            detected_lang = data['responseData'].get('match', 0.0)
            return translation, detected_lang

        return None, None
    except:
        return None, None


def get_word_definition(word):
    try:
        url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
        response = requests.get(url, timeout=5)
        data = response.json()

        if isinstance(data, list) and len(data) > 0:
            entry = data[0]
            word_text = entry.get('word', word)
            phonetic = entry.get('phonetic', '')

            meanings = []
            for meaning in entry.get('meanings', [])[:2]:
                part_of_speech = meaning.get('partOfSpeech', '')
                definitions = meaning.get('definitions', [])
                if definitions:
                    definition = definitions[0].get('definition', '')
                    example = definitions[0].get('example', '')
                    meanings.append({
                        'pos': part_of_speech,
                        'definition': definition,
                        'example': example
                    })

            return {
                'word': word_text,
                'phonetic': phonetic,
                'meanings': meanings
            }

        return None
    except:
        return None


def format_dictionary_message(word_data):
    message = f"📖 {word_data['word']}"

    if word_data['phonetic']:
        message += f" {word_data['phonetic']}"

    message += "\n\n"

    for i, meaning in enumerate(word_data['meanings'], 1):
        message += f"{i}. {meaning['pos'].upper()}\n"
        message += f"   {meaning['definition']}\n"
        if meaning['example']:
            message += f"   Пример: {meaning['example']}\n"
        message += "\n"

    return message
