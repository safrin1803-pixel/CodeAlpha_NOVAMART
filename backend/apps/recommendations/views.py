from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.products.serializers import ProductListSerializer
from .services import get_personalized_recommendations, get_recently_viewed, ShoppingAssistantService


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def recommendations_view(request):
    session_key = request.session.session_key or ''
    recs = get_personalized_recommendations(request.user, session_key, limit=8)
    recent = get_recently_viewed(request.user, session_key, limit=6)
    return Response({
        'recommended': ProductListSerializer(recs, many=True).data,
        'recently_viewed': ProductListSerializer(recent, many=True).data,
    })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def ai_assistant_view(request):
    query = str(request.data.get('query', '')).strip()
    response_payload = ShoppingAssistantService.respond(query)
    return Response(response_payload)
