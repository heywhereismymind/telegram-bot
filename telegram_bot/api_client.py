"""
API client for communicating with Django backend.
"""
import requests
import logging
from typing import List, Dict, Optional
from .config import API_ENDPOINTS

logger = logging.getLogger(__name__)


class DjangoAPIClient:
    """Клиент для работы с Django API."""
    
    def __init__(self):
        self.base_url = API_ENDPOINTS['tasks'].replace('/api/tasks/', '')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, method: str, url: str, **kwargs) -> Optional[Dict]:
        """Выполняет HTTP запрос к API."""
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json() if response.content else None
        except requests.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None
    
    def get_tasks(self, user_id: int = None, status: str = None) -> List[Dict]:
        """Получает список задач."""
        url = API_ENDPOINTS['tasks']
        params = {}
        
        if user_id:
            params['user_id'] = user_id
        if status:
            params['status'] = status
        
        response = self._make_request('GET', url, params=params)
        return response if response else []
    
    def get_user_tasks(self, user_id: int) -> List[Dict]:
        """Получает задачи пользователя."""
        url = API_ENDPOINTS['user_tasks'].format(user_id=user_id)
        response = self._make_request('GET', url)
        return response if response else []
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """Получает задачу по ID."""
        url = f"{API_ENDPOINTS['tasks']}{task_id}/"
        return self._make_request('GET', url)
    
    def create_task(self, task_data: Dict, user_id: int = 2) -> Optional[Dict]:
        """Создает новую задачу."""
        url = API_ENDPOINTS['user_tasks'].format(user_id=user_id)
        return self._make_request('POST', url, json=task_data)
    
    def update_task(self, task_id: str, task_data: Dict) -> Optional[Dict]:
        """Обновляет задачу."""
        url = f"{API_ENDPOINTS['tasks']}{task_id}/"
        return self._make_request('PUT', url, json=task_data)
    
    def delete_task(self, task_id: str) -> bool:
        """Удаляет задачу."""
        url = f"{API_ENDPOINTS['tasks']}{task_id}/"
        response = self._make_request('DELETE', url)
        return response is not None
    
    def get_categories(self) -> List[Dict]:
        """Получает список категорий."""
        url = API_ENDPOINTS['categories']
        response = self._make_request('GET', url)
        if response and 'results' in response:
            return response['results']
        return []
    
    def create_category(self, category_data: Dict) -> Optional[Dict]:
        """Создает новую категорию."""
        url = API_ENDPOINTS['categories']
        return self._make_request('POST', url, json=category_data)
    
    def get_user_statistics(self, user_id: int) -> Optional[Dict]:
        """Получает статистику пользователя."""
        url = API_ENDPOINTS['user_stats'].format(user_id=user_id)
        return self._make_request('GET', url)
    
    def create_user(self, user_data: Dict) -> Optional[Dict]:
        """Создает нового пользователя."""
        url = f"{API_ENDPOINTS['users']}create/"
        return self._make_request('POST', url, json=user_data)


# Глобальный экземпляр клиента
api_client = DjangoAPIClient()
