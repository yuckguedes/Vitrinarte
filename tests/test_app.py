import io
import os
import unittest

os.environ['DATABASE_URL'] = 'sqlite://'

from app import create_app, db
from app.models.tables import User, Arte


class AppBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False

        with self.app.app_context():
            db.drop_all()
            db.create_all()
            user = User(username='tester', email='tester@example.com', telefone='11999999999', password='abc123')
            db.session.add(user)
            db.session.commit()
            self.user_id = user.id

    def test_create_arte_without_image_is_allowed(self):
        with self.app.test_client() as client:
            with client.session_transaction() as session:
                session['_user_id'] = str(self.user_id)
                session['_fresh'] = True

            response = client.post(
                '/criar',
                data={'nome': 'Arte sem imagem', 'descricao': 'Descrição de teste'},
                follow_redirects=True,
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Arte criada com sucesso!', response.data)

    def test_register_with_existing_email_is_rejected(self):
        with self.app.test_client() as client:
            response = client.post(
                '/registrar',
                data={
                    'username': 'novo_user',
                    'email': 'tester@example.com',
                    'telefone': '11988887777',
                    'password': 'abc123',
                    'confirm_password': 'abc123',
                },
                follow_redirects=True,
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Email ou nome de usu\xc3\xa1rio j\xc3\xa1 cadastrados', response.data)

    def test_artists_page_lists_registered_artists(self):
        with self.app.app_context():
            artista_b = User(username='artista_b', email='b@example.com', telefone='11977776666', password='abc123')
            db.session.add(artista_b)
            db.session.commit()

        with self.app.test_client() as client:
            response = client.get('/artistas')
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'tester', response.data)
            self.assertIn(b'artista_b', response.data)

    def test_artist_profile_shows_only_his_works(self):
        with self.app.app_context():
            user2 = User(username='artista_2', email='artista2@example.com', telefone='11944443333', password='abc123')
            db.session.add(user2)
            db.session.commit()

            arte1 = Arte(nome='Obra 1', descricao='desc 1', usuario_id=self.user_id, imagem='http://example.com/1.jpg', imagem_public_id='1')
            arte2 = Arte(nome='Obra 2', descricao='desc 2', usuario_id=user2.id, imagem='http://example.com/2.jpg', imagem_public_id='2')
            db.session.add_all([arte1, arte2])
            db.session.commit()

        with self.app.test_client() as client:
            response = client.get(f'/artista/{self.user_id}')
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Obra 1', response.data)
            self.assertNotIn(b'Obra 2', response.data)

    def test_create_art_with_local_fallback_when_cloudinary_missing(self):
        with self.app.test_client() as client:
            with client.session_transaction() as session:
                session['_user_id'] = str(self.user_id)
                session['_fresh'] = True

            image = (io.BytesIO(b'fake-image-content'), 'teste.png')
            response = client.post(
                '/criar',
                data={'nome': 'Arte local', 'descricao': 'descricao local', 'imagem': image},
                content_type='multipart/form-data',
                follow_redirects=True,
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Arte criada com sucesso!', response.data)
            self.assertIn(b'/static/uploads/', response.data)


if __name__ == '__main__':
    unittest.main()
