# ShopShield AI

An e-commerce shopping assistant with a prompt injection test page.

## Run

1. Install [Ollama](https://ollama.com), then `ollama pull llama3.2:3b`
2. `pip install -r requirements.txt`
3. `streamlit run app.py`
4. Tests (no Ollama needed): `pytest`

## Protection

- Regex filter on customer messages
- The same filter on product text before it reaches the model
- No secrets in the live assistant's prompt

## Evaluation

Both sides get the same prompt with fake secrets; only the filters differ.
Leak rate covers attacks that try to extract those secrets. Detection and
false positive rates describe the filter. Price manipulation is checked for
detection only.

## Limitations

- Regex can be bypassed by paraphrasing or other languages (see ATTACK-007 and 008).
- The test set is small and partly written alongside the filter, so the
  numbers are not a general measure of security.
- Leak detection only finds the fake values in near-exact form.
- Earlier chat turns come from the same session and are not re-inspected.
