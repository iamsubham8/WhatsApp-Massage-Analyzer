import re
import pandas as pd

def preprocess(data):
    pattern = '\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'

    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    df = pd.DataFrame({'user_message': messages, 'message_date': dates})
    # convert message_date type - handle different date formats
    # Manual parsing using regex; supports optional AM/PM suffix
    def parse_date(date_str):
        try:
            if not isinstance(date_str, str):
                return pd.NaT
            # Example inputs:
            # "6/6/25, 19:46 - " or "6/6/25, 7:46 pm - "
            m = re.match(r'^(?P<day>\d{1,2})/(?P<month>\d{1,2})/(?P<year>\d{2,4}),\s(?P<hour>\d{1,2}):(?P<minute>\d{2})(?:\s?(?P<ampm>[AaPp][Mm]))?\s-\s$', date_str)
            if not m:
                return pd.NaT
            day = int(m.group('day'))
            month = int(m.group('month'))
            year_str = m.group('year')
            year = int(year_str) if len(year_str) == 4 else 2000 + int(year_str)
            hour = int(m.group('hour'))
            minute = int(m.group('minute'))
            ampm = m.group('ampm')
            if ampm:
                ampm = ampm.lower()
                if ampm == 'pm' and hour < 12:
                    hour += 12
                if ampm == 'am' and hour == 12:
                    hour = 0
            return pd.Timestamp(year, month, day, hour, minute)
        except Exception:
            return pd.NaT
    
    # Apply the custom parsing function
    df['message_date'] = df['message_date'].apply(parse_date)

    df.rename(columns={'message_date': 'date'}, inplace=True)
    # Drop rows where date parsing failed to avoid downstream errors
    df = df.dropna(subset=['date'])

    users = []
    messages = []
    for message in df['user_message']:
        entry = re.split('([\w\W]+?):\s', message)
        if entry[1:]:  # user name
            users.append(entry[1])
            messages.append(" ".join(entry[2:]))
        else:
            users.append('group_notification')
            messages.append(entry[0])

    df['user'] = users
    df['message'] = messages
    df.drop(columns=['user_message'], inplace=True)

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period

    return df
