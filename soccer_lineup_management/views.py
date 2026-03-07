from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import connection, reset_queries
from django.db.models import Prefetch, Q
from django.utils.timezone import now

from .models import Game, Team, UserPersonaMap, TeamPersonaDetail
from .serializers import (
    GameSerializer, PlayerSerializer, TeamSerializer,
    RegisterSerializer, LoginSerializer,
)


# ──────────────────────────────────────────────
# Auth endpoints
# ──────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token = Token.objects.create(user=user)
    return Response(
        {"token": token.key, "user_id": user.id, "username": user.username},
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password'],
    )
    if user is None:
        return Response(
            {"error": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    token, _ = Token.objects.get_or_create(user=user)
    return Response(
        {"token": token.key, "user_id": user.id, "username": user.username},
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
def logout_view(request):
    request.user.auth_token.delete()
    return Response({"detail": "Logged out."}, status=status.HTTP_200_OK)


# ──────────────────────────────────────────────
# Team page view
# ──────────────────────────────────────────────

#Api approach: I will need to fetch the row from games table with the given game detail id, but I will also need to
# fetch all the rows in game_player_data table with the same game detail id. The API will be triggering from the page of your
# team view where the user will have the game id on hand b/c the page is viewing a list of games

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


# ──────────────────────────────────────────────
# Dashboard API View - All Versions
# ──────────────────────────────────────────────

'''
Dashboard API View - All Versions
'''

@api_view(['GET'])
def dashboard_api_view(request):
    try:
        # Efficiently fetch teams via joins in a single query
        # Now uses the authenticated user from the token instead of a URL parameter
        teams = Team.objects.filter(
            teampersonadetail__userpersonamap__user=request.user
        ).distinct()

        serializer = TeamSerializer(teams, many=True)
        return Response({"teams": serializer.data}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def dashboard_api_view_print_db_queries(request):
    reset_queries()

    try:
        teams = Team.objects.filter(
            teampersonadetail__userpersonamap__user=request.user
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
def dashboard_api_view_inefficient(request):
    try:
        # Step 1: Find persona IDs for the user
        persona_ids = UserPersonaMap.objects.filter(user=request.user).values_list('persona_id', flat=True)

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
@permission_classes([AllowAny])
def my_api_view(request):
    data = {'message': 'Hello from DRF!', 'status': 'success'}
    return Response(data, status=status.HTTP_200_OK)
