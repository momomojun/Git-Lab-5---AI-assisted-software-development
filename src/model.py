"""Hugging Face model loading and inference helpers."""

from .config import MAX_NEW_TOKENS, MODEL_NAME

_model = None
_tokenizer = None


def _load_hugging_face_components():
    """Download (first time only) and build the model and tokenizer."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
    model.eval()
    return model, tokenizer


def load_model():
    """Load the tokenizer and model once for application lifetime."""
    global _model, _tokenizer
    if _model is None or _tokenizer is None:
        _model, _tokenizer = _load_hugging_face_components()
    return _model


def is_loaded() -> bool:
    """Report whether the model is already in memory."""
    return _model is not None and _tokenizer is not None


def predict(text: str) -> str:
    """Generate a response for input text."""
    if not is_loaded():
        load_model()

    inputs = _tokenizer(text, return_tensors="pt")
    output_ids = _model.generate(
        **inputs,
        max_new_tokens=MAX_NEW_TOKENS,
        do_sample=False,
        pad_token_id=getattr(_tokenizer, "eos_token_id", None),
    )
    # Return only the newly generated text, not the echoed prompt.
    prompt_length = len(inputs["input_ids"][0])
    return _tokenizer.decode(
        output_ids[0][prompt_length:], skip_special_tokens=True
    ).strip()
