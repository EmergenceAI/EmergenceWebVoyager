import json
import builtins as _builtins_module
from datetime import datetime, timedelta

# Build a restricted builtins dict: keep what Python's runtime needs
# (including __import__ for internal lazy imports like _strptime),
# but remove functions that enable arbitrary code execution or filesystem access.
# The string-level blocklist in generate_dynamic_data() prevents eval expressions
# from directly calling __import__, import, exec, eval, etc.
_DANGEROUS_BUILTINS = frozenset({
    "eval", "exec", "compile", "open",
    "getattr", "setattr", "delattr",
    "globals", "locals", "vars", "dir",
    "breakpoint", "input", "memoryview",
    "exit", "quit", "help",
})

_SAFE_BUILTINS = {
    k: v for k, v in vars(_builtins_module).items()
    if k not in _DANGEROUS_BUILTINS
}

def generate_valentines_week():
    now = datetime.now()
    year = now.year
    valentines_day = datetime(year, 2, 14)
    # Find the Sunday before or on Valentine's Day
    start_date = valentines_day - timedelta(days=valentines_day.weekday() + 1)
    # Find the Sunday after Valentine's Day
    end_date = start_date + timedelta(days=7)
    # If the current date is past the end date, update to the next year
    if now > end_date:
        year += 1
        valentines_day = datetime(year, 2, 14)
        start_date = valentines_day - timedelta(days=valentines_day.weekday() + 1)
        end_date = start_date + timedelta(days=7)
    date_range = f"Valentine's Day week, {start_date.strftime('%B %d')}-{end_date.strftime('%d')}, {year}"
    return date_range

def generate_weekend_dates_after_x_days(x_days):
    # Gets the weekend dates after x days in the format "Jan 20-22, 2025"
    now = datetime.now()
    target_date = now + timedelta(days=x_days)
    
    # Find the next Friday after the target date
    days_until_friday = (4 - target_date.weekday() + 7) % 7
    friday = target_date + timedelta(days=days_until_friday)
    sunday = friday + timedelta(days=2)
    
    # Format the dates
    date_range = f"{friday.strftime('%b %d')}-{sunday.strftime('%d')}, {friday.year}"
    return date_range


def generate_dynamic_data(evaluation_string):
    """Generate dynamic data based on the evaluation string."""

    safe_globals = {"__builtins__": _SAFE_BUILTINS}
    safe_locals = {
        "datetime": datetime,
        "now": datetime.now,
        "timedelta": timedelta,
        "generate_valentines_week": generate_valentines_week,
        "generate_weekend_dates_after_x_days": generate_weekend_dates_after_x_days
    }

    expression = evaluation_string[len("@eval:"):].strip()

    # Reject expressions containing dunder attributes or import attempts
    if any(token in expression for token in ("__", "import", "exec", "eval", "compile",
                                              "open", "getattr", "setattr", "delattr",
                                              "globals", "locals", "vars", "dir")):
        raise ValueError(f"Disallowed token in eval expression: {expression!r}")

    evaluated_expression = eval(expression, safe_globals, safe_locals)

    print(f"Evaluated expression: {evaluated_expression}")
    return evaluated_expression


template_data = None
# Open the questions JSON file
with open('webvoyager_template.json', 'r', encoding='utf-8') as questions_file:
    template_data = json.load(questions_file)

updated_data = []
updated_task_index=1
# Iterate over the baseline data and update with questions data
for index, item in enumerate(template_data, start=1):
    # Create intent_updated field
    intent_updated = item['intent_template']
    for key, value in item['instantiation_dict'].items():
        #print(f"Key: {key}, Value: {value}")
        if value.startswith("@eval:"):  # For @eval prefix
            value = generate_dynamic_data(value)
        intent_updated = intent_updated.replace(f"{{{{{key}}}}}", str(value))
        questions_for_annotators=item['questions_for_annotation']
        for q_index, question in enumerate(questions_for_annotators):
            question = question.replace(f"{{{{{key}}}}}", str(value))
            questions_for_annotators[q_index] = question
    item['task'] = intent_updated
    item['answer_type'] = item.get('reference_answer_type', 'possible')
    item['golden_answer'] = item.get('reference_answers', '')
    if item.get('status') and "remove" in item.get('status'):
        continue
    domain=item['domain']
    if item['answer_type'] == 'golden':
        updated_data.append({"index":updated_task_index,"domain":domain,"task":intent_updated, "questions_for_annotation":item['questions_for_annotation'], "golden_answer": item['golden_answer']})
    else:
        updated_data.append({"index":updated_task_index,"domain":domain,"task":intent_updated, "questions_for_annotation":item['questions_for_annotation']})
    updated_task_index+=1
today_date = datetime.now().strftime("%d_%m_%Y")

new_file_name = f'webvoyager_instantiated_{today_date}.json'
# Write the modified contents to a new JSON file
with open(new_file_name, 'w') as new_file:
    json.dump(updated_data, new_file, indent=4)
