from datetime import timezone
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from .models import Game, Team, UserPersonaMap, TeamPersonaDetail
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import GameSerializer, PlayerSerializer, TeamSerializer
from django.db import connection, reset_queries
from django.db.models import Prefetch, Q
from django.utils.timezone import now
from rest_framework.decorators import api_view
from django.shortcuts import render

#Api approach: I will need to fetch the row from games table with the given game detail id, but I will also need to 
# fetch all the rows in game_player_data table with the same game detail id. The API will be triggering from the page of your 
# team view where the user will have the game id on hand b/c the page is viewing a list of games

#Change the name of this to be gameDetail or something like that
def index(request, game_detail_id):
    response = "You're looking at the results of game detail %s."
    return HttpResponse(response % game_detail_id)


'''
Team Page View 

Need to fetch
 upcoming games - games table fetch all with either a home team id or away team id matching the team id and where game_scheduled_start_datetime is in the future
 past games - games table fetch all with either a home team id or away team id matching the team id and where game_scheduled_start_datetime is in the past
 all players on team and their jersey numbers and positions - team_persona_detail table fetch all with team id matching the team id
 
'''

@api_view(['GET'])
def team_page_view(request, team_id):
    current_time = now()

    # Prefetch and optimize related data
    team = (
        Team.objects
        .prefetch_related(
            Prefetch(
                'games',
                queryset=Game.objects
                    .select_related('home_team', 'away_team')
                    .order_by('game_scheduled_start_datetime')
            ),
            'teampersonadetail_set'
        )
        .get(id=team_id)
    )

    all_games = list(team.games.all())
    upcoming_games = [g for g in all_games if g.game_scheduled_start_datetime >= current_time]
    past_games = [g for g in all_games if g.game_scheduled_start_datetime < current_time][::-1]

    # Serialize data
    upcoming_games_data = GameSerializer(upcoming_games, many=True).data
    past_games_data = GameSerializer(past_games, many=True).data
    players_data = PlayerSerializer(team.teampersonadetail_set.all(), many=True).data

    data = {
        'team': {
            'id': team.id,
            'name': team.name
        },
        'upcoming_games': upcoming_games_data,
        'past_games': past_games_data,
        'players': players_data
    }

    return Response(data)


'''
Dashboard API View - All Versions
'''

@api_view(['GET'])
def dashboard_api_view(request, user_id):
    try:
        # Efficiently fetch teams via joins in a single query
        teams = Team.objects.filter(
            teampersonadetail__userpersonamap__user_id=user_id
        ).distinct()

        serializer = TeamSerializer(teams, many=True)
        return Response({"teams": serializer.data}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def dashboard_api_view_print_db_queries(request, user_id):
    reset_queries()
    
    try:
        teams = Team.objects.filter(
            teampersonadetail__userpersonamap__user_id=user_id
        ).distinct()

        serializer = TeamSerializer(teams, many=True)
        response = Response({"teams": serializer.data}, status=status.HTTP_200_OK)

        # Debug: Print SQL queries
        from pprint import pprint
        pprint(connection.queries)

        return response
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def dashboard_api_view_inefficient(request, user_id):
    try:
        # Step 1: Find persona IDs for the user
        persona_ids = UserPersonaMap.objects.filter(user_id=user_id).values_list('persona_id', flat=True)

        # Step 2: Find team IDs from personas
        team_ids = TeamPersonaDetail.objects.filter(id__in=persona_ids).values_list('team_id', flat=True).distinct()

        # Step 3: Fetch team objects
        teams = Team.objects.filter(id__in=team_ids)

        # Step 4: Serialize the data
        serializer = TeamSerializer(teams, many=True)

        # Step 5: Return API response
        return Response({"teams": serializer.data}, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Using Django REST Framework
@api_view(['GET'])
def my_api_view(request):
    data = {'message': 'Hello from DRF!', 'status': 'success'}
    return Response(data, status=status.HTTP_200_OK)