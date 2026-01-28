# app/__init__.py
from flask import Flask
from .views import init_views
from .commands.raw_command import init_commands
from .db.raw_connection import connect


def fix_sequences_on_startup():
    """Исправляет последовательности при запуске приложения"""
    try:
        conn = connect()
        with conn.cursor() as cursor:
            # Простой и безопасный способ
            cursor.execute("""
                DO $$
                BEGIN
                    -- Для каждой таблицы пытаемся исправить последовательность
                    PERFORM setval('users_id_seq', COALESCE((SELECT MAX(id) FROM users), 1), false);
                    PERFORM setval('surveys_id_seq', COALESCE((SELECT MAX(id) FROM surveys), 1), false);
                    PERFORM setval('options_id_seq', COALESCE((SELECT MAX(id) FROM options), 1), false);
                    PERFORM setval('votes_id_seq', COALESCE((SELECT MAX(id) FROM votes), 1), false);
                    PERFORM setval('vote_options_id_seq', COALESCE((SELECT MAX(id) FROM vote_options), 1), false);
                EXCEPTION
                    WHEN others THEN
                        -- Если что-то пошло не так, просто игнорируем
                        RAISE NOTICE 'Could not fix sequences: %%', SQLERRM;
                END $$;
            """)
            conn.commit()
            print("✅ Database sequences checked/fixed")
    except Exception as e:
        print(f"⚠️ Could not fix sequences (might be first run): {e}")
    finally:
        if 'conn' in locals():
            conn.close()


def create_app():
    app = Flask(__name__)

    # Исправляем последовательности при запуске
    fix_sequences_on_startup()

    # Инициализация команд и представлений
    init_commands(app)
    init_views(app)

    return app