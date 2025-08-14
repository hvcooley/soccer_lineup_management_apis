from django.db import models


class User(models.Model):
    username = models.CharField(max_length=200)
    password = models.CharField(max_length=200)
    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200)


class Team(models.Model):
    name = models.CharField(max_length=200)
    # A true ManyToManyField to all games involving this team
    games = models.ManyToManyField(
        'Game',
        through='GameTeamMap',
        related_name='teams'
    )

class TeamPersonaDetail(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    persona_role = models.CharField(max_length=200)
    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200)
    jersey_num = models.IntegerField()
    persona_position = models.CharField(max_length=200)
    is_active = models.BooleanField()


class UserPersonaMap(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    persona = models.ForeignKey(TeamPersonaDetail, on_delete=models.CASCADE)


class Game(models.Model):
    home_team = models.ForeignKey(Team, related_name='home_games', on_delete=models.CASCADE)
    away_team = models.ForeignKey(Team, related_name='away_games', on_delete=models.CASCADE)
    game_scheduled_start_datetime = models.DateTimeField()
    actual_start_datetime = models.DateTimeField(null=True, blank=True)
    home_team_goals = models.IntegerField(null=True, blank=True)
    away_team_goals = models.IntegerField(null=True, blank=True)

class GameTeamMap(models.Model):
    """Through table so a Team can relate to all its Games."""
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    game = models.ForeignKey(Game, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('team', 'game')

class GamePlayerData(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    player = models.ForeignKey(TeamPersonaDetail, on_delete=models.CASCADE)
    is_starter = models.BooleanField()
    goals = models.IntegerField(null=True, blank=True)
    assists = models.IntegerField(null=True, blank=True)


class Substitution(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    player_on = models.ForeignKey(TeamPersonaDetail, related_name='substituted_on', on_delete=models.CASCADE)
    player_off = models.ForeignKey(TeamPersonaDetail, related_name='substituted_off', on_delete=models.CASCADE)
    substitution_time = models.DateTimeField()


class TeamPlayerActiveDatesAudit(models.Model):
    persona = models.ForeignKey(TeamPersonaDetail, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    datetime_joined_team = models.DateTimeField()
    datetime_left_team = models.DateTimeField(null=True, blank=True)