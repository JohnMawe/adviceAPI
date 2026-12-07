from flask import Blueprint, request, jsonify
from app.database import db
from app.models import Mood
from app.utility import response_builder
from app.schemas.mood_schemas import MoodValidator
from pydantic import ValidationError

mood_bp = Blueprint("mood", __name__)

# Helper functions

def mood_dict_builder(mood_id, mood, slug):
    return {
        "mood_id": mood_id,
        "mood": mood,
        "slug": slug

    }

def validate_mood_payload():

     payload = request.get_json(silent=True)

     try:
         data = MoodValidator.model_validate(payload)
         return data, None

     except ValidationError as error:
         errors = error.errors(include_context=False)

         if any(err["type"] == "model_type" for err in errors):
             return None, (
                jsonify(
                    response_builder(
                        "Request body must be JSON"
                    )
                ), 400
             )

         request_fields = {
            err["loc"][0]
            for err in errors
            if err["type"] == "missing" and err["loc"]

         }

         if request_fields:
             return None, (
                response_builder(
                    "'mood' and 'slug' field are required",
                    state="Failed"
                )
             )

         message = "Invalid mood data"

         for err in errors:
             field =err["loc"][0] if err["loc"] else None

             if field == "mood":
                 if err["type"] == "string_type":
                     message = "Mood name must be a string"
                 elif err["type"] == "value_error":
                     message = "Mood name cannot be empty"

             elif field == "slug":
                 if err["type"] == "string_type":
                     message = "Slug name must be a string"

         return None, (
            jsonify(
                response_builder(
                    message,
                    state="Failed"
                )
            ), 400
         )

def validate_mood_exists(mood_id):
    mood = db.session.get(Mood, mood_id)
    if mood is None:
        return None, (
            jsonify(
                response_builder(
                    "Mood ID not found",
                    state="Failed"
                )
            ), 404
        )

    return mood, None

# ===============================================================
#                         ROUTES
#================================================================

# ==================== Get all mood ==============================

@mood_bp.route("/mood", methods=["GET"])
def get_moods():
    mood_list = Mood.query.all()

    if not mood_list:
        return jsonify(
            response_builder(
                "No available mood",
                state="Success"
            )
        ), 200


    moods = [
        mood_dict_builder(
            mood.mood_id,
            mood.mood,
            mood.slug
          )

        for mood in mood_list
    ]

    return jsonify(
        response_builder(
            "All moods",
            state="Success",
            data=moods
        )
    ), 200

# ================== Get mood by ID =============================

@mood_bp.route('/mood/<int:mood_id>', methods=["GET"])
def mood(mood_id):
    mood, exist_error = validate_mood_exists(mood_id)
    if exist_error:
        return exist_error

    mood_dict = mood_dict_builder(
        mood.mood_id,
        mood.mood,
        mood.slug
    )

    return jsonify(
        response_builder(
            "Mood retrieved successfully",
            state="Success",
            data=mood_dict
        )
    ), 200

# =================== Create new mood ===========================

@mood_bp.route('/mood', methods=["POST"])
def create_mood():
    data, error = validate_mood_payload()
    if error:
        return error

    mood = Mood(
        mood=data.mood,
        slug=data.slug
    )

    db.session.add(mood)
    db.session.commit()

    mood_dict = mood_dict_builder(
        mood.mood_id,
        mood.mood,
        mood.slug
    )

    return jsonify(
        response_builder(
            "Mood saved successfully",
            state="Success",
            data=mood_dict
        )
    ), 201

# ================== Update existing mood ================================

@mood_bp.route("/mood/<int:mood_id>", methods=["PUT"])
def update_mood(mood_id):
    mood, exist_error = validate_mood_exists(mood_id)
    if exist_error:
        return exist_error

    data, error = validate_mood_payload()
    if error:
        return error

    mood.mood = data.mood
    mood.slug = data.slug

    db.session.commit()

    mood_dict = mood_dict_builder(
        mood.mood_id,
        mood.mood,
        mood.slug
    )

    return jsonify(
        response_builder(
            "Mood updated successfully",
            state="Success",
            data=mood_dict
        )
    ), 200

# ================== Delete mood ================================

@mood_bp.route("/mood/<int:mood_id>", methods=["DELETE"])
def delete_mood(mood_id):
    mood, exist_error = validate_mood_exists(mood_id)
    if exist_error:
        return exist_error

    db.session.delete(mood)
    db.session.commit()

    return "", 204

