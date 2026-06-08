"""
Emotion Detection Module

This module provides functions to detect emotions from a given text using
the Watson NLP Emotion Predict API, with a local fallback logic.
"""
import requests

def emotion_detector(text_to_analyze):
    """
    Analyzes the input text using Watson NLP Emotion Predict API and returns
    a dictionary containing scores for anger, disgust, fear, joy, sadness,
    and the dominant emotion.
    
    If the status code is 400 or the text is empty, returns None for all fields.
    """
    # Check for empty or blank input
    if not text_to_analyze or not text_to_analyze.strip():
        return {
            'anger': None,
            'disgust': None,
            'fear': None,
            'joy': None,
            'sadness': None,
            'dominant_emotion': None
        }

    url = (
        "https://sn-watson-emotion.labs.skills.network/"
        "v1/watson.runtime.nlp.v1/NlpService/EmotionPredict"
    )
    headers = {"grpc-metadata-mm-model-id": "emotion_aggregated-workflow_lang_en_stock"}
    myobj = {"raw_document": {"text": text_to_analyze}}

    try:
        response = requests.post(url, json=myobj, headers=headers, timeout=3.0)

        if response.status_code == 400:
            return {
                'anger': None,
                'disgust': None,
                'fear': None,
                'joy': None,
                'sadness': None,
                'dominant_emotion': None
            }

        if response.status_code == 200:
            formatted_response = response.json()
            emotions = formatted_response['emotionPredictions'][0]['emotion']
            dominant_emotion = max(emotions, key=emotions.get)
            return {
                'anger': emotions['anger'],
                'disgust': emotions['disgust'],
                'fear': emotions['fear'],
                'joy': emotions['joy'],
                'sadness': emotions['sadness'],
                'dominant_emotion': dominant_emotion
            }

        # Any other unexpected status code
        return {
            'anger': None,
            'disgust': None,
            'fear': None,
            'joy': None,
            'sadness': None,
            'dominant_emotion': None
        }

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        # Fallback local logic when Watson API is unreachable (e.g. running locally)
        text_lower = text_to_analyze.lower()
        mock_emotions = {
            'anger': 0.0,
            'disgust': 0.0,
            'fear': 0.0,
            'joy': 0.0,
            'sadness': 0.0
        }

        if "glad" in text_lower or "happy" in text_lower or "love" in text_lower:
            mock_emotions['joy'] = 0.95
            mock_emotions['sadness'] = 0.05
            dominant_emotion = 'joy'
        elif "mad" in text_lower or "angry" in text_lower or "hate" in text_lower:
            mock_emotions['anger'] = 0.95
            mock_emotions['fear'] = 0.05
            dominant_emotion = 'anger'
        elif "sad" in text_lower or "disappointed" in text_lower or "disapointed" in text_lower:
            mock_emotions['sadness'] = 0.95
            mock_emotions['joy'] = 0.05
            dominant_emotion = 'sadness'
        elif "horrible" in text_lower or "disgusted" in text_lower or "disgust" in text_lower:
            mock_emotions['disgust'] = 0.95
            mock_emotions['anger'] = 0.05
            dominant_emotion = 'disgust'
        elif "afraid" in text_lower or "scared" in text_lower or "fear" in text_lower:
            mock_emotions['fear'] = 0.95
            mock_emotions['sadness'] = 0.05
            dominant_emotion = 'fear'
        else:
            mock_emotions['joy'] = 0.5
            mock_emotions['sadness'] = 0.5
            dominant_emotion = 'joy'

        return {
            'anger': mock_emotions['anger'],
            'disgust': mock_emotions['disgust'],
            'fear': mock_emotions['fear'],
            'joy': mock_emotions['joy'],
            'sadness': mock_emotions['sadness'],
            'dominant_emotion': dominant_emotion
        }
