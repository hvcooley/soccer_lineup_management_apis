# serializers.py

from rest_framework import serializers
from .models import Game, Team, TeamPersonaDetail

class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name']

class GameSerializer(serializers.ModelSerializer):
    home_team = TeamSerializer(read_only=True)
    away_team = TeamSerializer(read_only=True)

    class Meta:
        model = Game
        fields = [
            'id',
            'game_scheduled_start_datetime',
            'home_team',
            'away_team',
            'home_team_goals',
            'away_team_goals',
        ]

class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamPersonaDetail  # Replace with your actual player model
        fields = ['id', 'first_name', 'last_name', 'jersey_num', 'persona_position']   # Replace 'name' with actual player fields