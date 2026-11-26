import json
import os
import sqlite3
from pathlib import Path
from django.http import JsonResponse
from django.urls import path
from lab.core import Store

ROOT = Path(__file__).resolve().parents[1]


def endpoint(request, architecture, action, record_id=None):
    if architecture not in ('central', 'chain'):
        return JsonResponse({}, status=404)
    if request.headers.get('Authorization') != 'Bearer ' + os.environ.get('LAB_TOKEN', 'local-demo'):
        return JsonResponse({'error': 'unauthorized'}, status=401)
    store = Store(ROOT / 'data' / 'lab' / f'{architecture}.sqlite', architecture == 'chain')
    try:
        if action == 'reset' and request.method == 'POST':
            store.reset()
            return JsonResponse({'ok': True})
        if action == 'records' and request.method == 'POST':
            store.write(json.loads(request.body), create=True)
            return JsonResponse({'ok': True}, status=201)
        if action == 'record' and request.method == 'GET':
            return JsonResponse(store.read(record_id))
        if action == 'record' and request.method == 'PATCH':
            record = store.read(record_id)
            record['status'] = json.loads(request.body)['status']
            store.write(record)
            return JsonResponse({'ok': True})
        if action == 'tamper' and request.method == 'POST':
            store.tamper(record_id)
            return JsonResponse({'alteration_applied': True})
        if action == 'verify' and request.method == 'GET':
            return JsonResponse({'tampering_detected': store.verify(record_id)})
        return JsonResponse({}, status=405)
    except KeyError:
        return JsonResponse({}, status=404)
    except (ValueError, sqlite3.IntegrityError):
        return JsonResponse({}, status=400)


urlpatterns = [path('<str:architecture>/<str:action>/', endpoint), path('<str:architecture>/<str:action>/<str:record_id>/', endpoint)]
