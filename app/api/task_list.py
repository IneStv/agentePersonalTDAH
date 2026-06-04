"""
CRUD listas de tareas.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import app.services.taskListService as taskListService
from app.core.database import get_db

router = APIRouter(prefix="/task-lists", tags=["task-lists"])

# task_cache = False
# task_cache_time = None
# Si cambia el end_time de una tarea, se crea una nueva tarea
# o se asigna a la lista Sin Especificar/None
# se debe usar calculateSpecialTaskList para actualizar las especiales
# tambien hay que tener en cuenta la fecha


@router.post(
    "/",
    response_model=taskListService.TaskListResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_task_list",
)
def create_task_list(
    task_list: taskListService.TaskListCreate, db: Session = Depends(get_db)
) -> taskListService.TaskListResponse:
    """Crea una nueva lista de tareas"""
    try:
        db_task_list = taskListService.createTaskList(task_list, db)
        return db_task_list
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/",
    response_model=taskListService.ListTaskListsResponse,
    status_code=status.HTTP_200_OK,
    operation_id="list_task_lists_with_pagination",
)
def list_task_lists(
    skip: int = 0, limit: int = 10, db: Session = Depends(get_db)
) -> taskListService.ListTaskListsResponse:
    """Lista todas las listas de tareas, limit debe ser una valor mayor a 0,  no incluye sus tareas asociadas"""
    try:
        db_task_lists = taskListService.listTaskLists(skip, limit, db)
        return db_task_lists
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/{task_list_id}",
    response_model=taskListService.TaskListCompleteResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_task_list_by_id",
)
def get_task_list(
    task_list_id: int, db: Session = Depends(get_db)
) -> taskListService.TaskListCompleteResponse:
    """
    Obtiene una lista de tareas por su ID, incluyendo sus tareas asociadas
    """
    try:
        db_task_list = taskListService.getTaskListById(task_list_id, db)
        if db_task_list is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Task list not found"
            )
        return db_task_list
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/special/{special}",
    response_model=taskListService.TaskListCompleteResponse,
    status_code=status.HTTP_200_OK,
    operation_id="get_special_task_lists",
)
def get_special_task_lists(
    special: int, db: Session = Depends(get_db)
) -> taskListService.TaskListCompleteResponse:
    """
    Obtiene una de las 4 listas de tareas especiales
        Hay 4 listas de tareas especiales que se crean automáticamente al iniciar la aplicación:
        - Sin Especificar (special 0): Para cualquier tarea que este en una lista
        - Hoy (special 1): Para tareas con fecha de vencimiento hoy
        - Semana (special 2): Para tareas con fecha de vencimiento esta semana
        - Mes (special 3): Para tareas con fecha de vencimiento este mes
    """
    if special not in [0, 1, 2, 3]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid special list type. Must be 0 (Sin Especificar), 1 (Hoy), 2 (Semana) or 3 (Mes).",
        )
    try:
        db_task_lists = taskListService.getTaskListBySpecial(
            special, date=datetime.now(timezone.utc), db=db
        )
        if db_task_lists is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Special task list not found",
            )
        return db_task_lists
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/{task_list_id}",
    response_model=taskListService.TaskListResponse,
    status_code=status.HTTP_200_OK,
    operation_id="update_task_list_by_id",
)
def update_task_list(
    task_list_id: int,
    task_list_update: taskListService.TaskListUpdate,
    db: Session = Depends(get_db),
) -> taskListService.TaskListResponse:
    """Actualiza una lista de tareas por su ID"""
    try:
        db_task_list = taskListService.updateTaskList(
            task_list_id, task_list_update, db
        )
        if db_task_list is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Task list not found"
            )
        return db_task_list
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/{task_list_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    operation_id="delete_task_list_by_id",
)
def delete_task_list(task_list_id: int, db: Session = Depends(get_db)):
    """Elimina una lista de tareas por su ID, no se pueden eliminar las listas especiales"""
    try:
        deleted = taskListService.deleteTaskList(task_list_id, db)
        if deleted is False:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task list not found or cannot be deleted",
            )
        else:
            return {"detail": "Task list deleted successfully"}
    except taskListService.TaskListException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
