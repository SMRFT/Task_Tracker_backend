from djongo import models
from django.utils import timezone

class AuditModel(models.Model):
    created_by = models.CharField(max_length=100, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    lastmodified_by = models.CharField(max_length=100, blank=True, null=True)
    lastmodified_date = models.DateTimeField(blank=True, null=True)
    class Meta:
        abstract = True

class Board(AuditModel):
    boardId = models.PositiveIntegerField(unique=True, blank=True, editable=False, primary_key=True)
    boardName = models.CharField(max_length=255)
    boardColor = models.CharField(max_length=250)
    employeeId = models.CharField(max_length=50)
    members = models.JSONField(default=list) # List of employeeIds
    is_active = models.BooleanField()
    def save(self, *args, **kwargs):
        if not self.boardId:
            last_board = Board.objects.order_by('-boardId').first()
            self.boardId = (last_board.boardId + 1) if last_board and last_board.boardId else 1
        super(Board, self).save(*args, **kwargs)
    class Meta:
        db_table = 'board'
        verbose_name = 'Board'
        verbose_name_plural = 'Boards'
    def __str__(self):
        return f"{self.boardName} ({self.boardId})"

class Notification(models.Model):
    employeeId = models.CharField(max_length=50)
    cardId = models.PositiveIntegerField()
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)

    lastmodified_date = models.DateTimeField(blank=True, null=True)

class Card(AuditModel):
    boardId = models.PositiveIntegerField()
    boardName = models.CharField(max_length=255)
    employeeId = models.CharField(max_length=50)
    cardId = models.PositiveIntegerField(unique=True, blank=True, editable=False, primary_key=True)
    cardName = models.CharField(max_length=255)
    columnId = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    comment = models.JSONField(blank=True, default=list) # Ensure default is list
    startdate = models.DateField(blank=True, null=True) # Allow null for optional dates
    enddate = models.DateField(blank=True, null=True)
    enddate = models.DateField(blank=True, null=True)
    members = models.JSONField(default=list)
    attachments = models.JSONField(blank=True, default=list) # List of {name, url/base64, type}
    last_mail_sent_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        if not self.cardId:
            last_card = Card.objects.order_by('-cardId').first()
            self.cardId = (last_card.cardId + 1) if last_card and last_card.cardId else 1
        
        # Check for updates to trigger notifications
        old_card = None
        if self.pk:
            try:
                old_card = Card.objects.get(pk=self.pk)
            except Card.DoesNotExist:
                pass
                
        super(Card, self).save(*args, **kwargs)
        
        if old_card:
            if self.members != old_card.members:
                self.send_member_update_notification(old_card)
            if self.description != old_card.description:
                self.send_description_update_notification()
            if self.comment != old_card.comment:
                self.send_comment_update_notification()
                
    def send_member_update_notification(self, old_card):
        # Handle potential list of dicts or list of IDs slightly gracefully
        old_members = set()
        if old_card.members:
             old_members = {m.get('employeeId') for m in old_card.members if isinstance(m, dict) and 'employeeId' in m}
        
        new_members = set()
        if self.members:
            new_members = {m.get('employeeId') for m in self.members if isinstance(m, dict) and 'employeeId' in m}

        added_members = new_members - old_members
        for member_id in added_members:
            if member_id:
                Notification.objects.create(
                    employeeId=member_id,
                    cardId=self.cardId,
                    message=f"You've been added to the card '{self.cardName}'.",
                )
        
        # Notify all current members about changes
        for member_id in old_members.union(new_members):
            if member_id:
                Notification.objects.create(
                    employeeId=member_id,
                    cardId=self.cardId,
                    message=f"Members have been removed/updated in the card '{self.cardName}'.",
                )

    def send_description_update_notification(self):
        if self.members:
            for member in self.members:
                if isinstance(member, dict) and 'employeeId' in member:
                    Notification.objects.create(
                        employeeId=member['employeeId'],
                        cardId=self.cardId,
                        message=f"The description for the card '{self.cardName}' has been updated.",
                    )

    def send_comment_update_notification(self):
        if self.members:
            for member in self.members:
                 if isinstance(member, dict) and 'employeeId' in member:
                    Notification.objects.create(
                        employeeId=member['employeeId'],
                        cardId=self.cardId,
                        message=f"A new comment has been added to the card '{self.cardName}'.",
                    )
    class Meta:
        db_table = 'card'
        verbose_name = 'Card'
        verbose_name_plural = 'Cards'
    def __str__(self):
        return f"{self.cardName} ({self.cardId})"
