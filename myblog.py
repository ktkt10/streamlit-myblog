# ----- 個人ブログ表示アプリを作成してみよう！ -----
#【必要な実装内容】
#・Streamlitを使用して基本的なWebアプリを作成。
#・ユーザーがテキストを入力できるフォームを作成。
#・入力されたテキストをWebページ上に表示。
#・基本的なレイアウト調整（カラム、サイドバーの使用）。
#
#【チャレンジ内容】
#・テキストにスタイル（太字、イタリックなど）を適用する機能。
#・簡単な画像アップロードと表示機能。
#
#【実装内容】
#・ブログ記事はposts.json, プロフィールはprofile.jsonファイル, adminユーザー情報はusers.jsonに保存
#・画像ファイルはBase64エンコード(画像のバイナリデータをテキストに変換)してposts.jsonに埋め込み
#・プロフィール画像は複数の拡張子(png, jpg, jpeg)に対応
#・記事一覧で編集と削除が可能
#・アップロードした画像は幅400pxに統一して表示
#・ログイン機能(サイドバー)...管理ユーザーの時だけ投稿ページ,記事一覧の編集・削除ボタン.文字装飾オプションを表示
#・エラーハンドリング...記事、プロフィール、ユーザー情報読み込み時
#・記事一覧にバナー...このプログラムと同じフォルダにbanner.pngファイルを置く
#
# 【公開方法】
#・GitHubにコードをアップ → Streamlit Community Cloudに登録 → リポジトリを選んでデプロイ → URLを共有
# アップするファイル
# 必須 = myblog.py, requirements.txt
# 任意 = banner.png, profile_image.png
# 任意 = posts.json(初回起動時に自動生成される), profile.json(プロフィールを保存したら作られる)
# users.jsonは自動で作られるのでアップロードしない(admin/password でログインして動作確認できる)

import streamlit as st
import json # json, os, base64, datetimeはすべてPythonの標準ライブラリ (pip install不要)
import os
import base64 
from datetime import datetime

# ==================== 保存先ファイル名 ==============

POSTS_FILE = 'posts.json'         # ブログ記事の保存先
PROFILE_FILE = 'profile.json'     # プロフィールの保存先
PROFILE_IMAGE_FILE = 'profile_image'  # プロフィール画像（拡張子なし）
USERS_FILE = 'users.json'         # ログインユーザー情報の保存先
BANNER_IMAGE_FILE = 'banner'      # バナー画像（拡張子なし）

# ==================== 関数定義 ====================

# JSONからブログ記事を読み込む
def load_posts():
    if os.path.exists(POSTS_FILE):
        try:
            with open(POSTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            st.error('posts.json の読み込みに失敗しました。ファイルを確認してください。')
            return [] # 空リスト [] を返す
    return []  # ファイルが存在しない場合は空リストを返す

# ブログ記事をJSONに保存する
def save_posts(posts):
    with open(POSTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

# アップロードされた画像をBase64文字列に変換する（JSONに埋め込むため）
def encode_image(uploaded_file):
    return base64.b64encode(uploaded_file.getbuffer()).decode('utf-8')

# JSONからプロフィールを読み込む
def load_profile():
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            st.error('profile.json の読み込みに失敗しました。ファイルを確認してください。')
            return {'name': '', 'bio': ''} # デフォルト値を返す
    return {'name': '', 'bio': ''}  # ファイルが存在しない場合はデフォルト値を返す

# プロフィールをJSONに保存する
def save_profile(profile):
    with open(PROFILE_FILE, 'w', encoding='utf-8') as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)

# 保存済みのプロフィール画像を読み込む（png/jpg/jpeg の順に探す）
def load_profile_image():
    for ext in ['png', 'jpg', 'jpeg']:
        filepath = f"{PROFILE_IMAGE_FILE}.{ext}"
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                return f.read()
    return None # 画像が存在しない場合はNoneを返す

# プロフィール画像を保存する（既存の画像は拡張子違いも含めて削除してから保存）
def save_profile_image(uploaded_file):
    # アップロードされたファイル名から拡張子を取得して、そのまま保存
    ext = uploaded_file.name.split('.')[-1].lower() # アップロードファイルの拡張子を取得
    filepath = f"{PROFILE_IMAGE_FILE}.{ext}"
    # 既存の画像ファイルを削除（別拡張子が残らないように）
    for old_ext in ['png', 'jpg', 'jpeg']:
        old_path = f"{PROFILE_IMAGE_FILE}.{old_ext}"
        if os.path.exists(old_path):
            os.remove(old_path)
    with open(filepath, 'wb') as f:
        f.write(uploaded_file.getbuffer())

# バナー画像を読み込む（png/jpg/jpeg の順に探す）
def load_banner_image():
    for ext in ['png', 'jpg', 'jpeg']:
        filepath = f"{BANNER_IMAGE_FILE}.{ext}"
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                return f.read()
    return None        

# マークダウンのヘルパーメッセージ
def show_markdown_help():
    st.caption(
        "📝 **部分的な文字装飾はMarkdown記法で入力できます** ｜ "
        "`**太字**` → **太字** ｜ "
        "`*イタリック*` → *イタリック* ｜ "
        "`***太字＋イタリック***` → ***太字＋イタリック***"
    )

# ===== ログイン関連の関数

# ユーザー情報をJSONから読み込む（なければデフォルトユーザーを作成）
def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            st.error('users.json の読み込みに失敗しました。ファイルを確認してください。')
            return {} # 空辞書 {} を返す（ログイン不可になる）
    # 初回起動時：デフォルトの管理者アカウントを作成して保存
    default_users = {'admin': 'password'} # ユーザー名=admin, パスワード=passwordで作る
    save_users(default_users)
    return default_users

# ユーザー情報をJSONに保存する
def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

# ログイン認証（ユーザー名とパスワードが一致するか確認）
def authenticate(username, password):
    users = load_users()
    return users.get(username) == password

# ==================== session_state の初期化 ============
# アプリ起動時に一度だけ実行される

# 起動時にJSONから読み込む
if 'posts' not in st.session_state:
    st.session_state.posts = load_posts() # 保存済み記事を読み込む

if 'profile' not in st.session_state:
    st.session_state.profile = load_profile() # 保存済みプロフィールを読み込む

if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False  # デフォルトは未ログイン

# ==================== 画面の実装 ==========================

# 1) サイドバー
# st.sidebar.title('個人ブログ')
# ログイン中かどうかでサイドバーの表示を切り替え
if st.session_state.is_admin:
    # ログイン中：ステータスとログアウトボタンを表示
    st.sidebar.success('管理者としてログイン中')
    if st.sidebar.button('ログアウト'):
        st.session_state.is_admin = False
        st.rerun()
else:
    # 未ログイン：ログインフォームを表示
    st.sidebar.markdown('---')
    st.sidebar.markdown('**管理者ログイン**')
    with st.sidebar.form('login_form'):
        username = st.text_input('ユーザー名')
        password = st.text_input('パスワード', type='password')  # type='password'で入力を隠す
        login_clicked = st.form_submit_button('ログイン')
        if login_clicked:
            if authenticate(username, password):
                st.session_state.is_admin = True
                st.rerun()
            else:
                st.error('ユーザー名またはパスワードが違います')

st.sidebar.markdown('---')

# メニュー：管理者は「投稿」も表示、一般ユーザーは「記事一覧」「プロフィール」のみ
if st.session_state.is_admin:
    menu_options = ['投稿', '記事一覧', 'プロフィール']
else:
    menu_options = ['記事一覧', 'プロフィール']

page = st.sidebar.radio('メニュー', menu_options)

# 文字装飾オプション（管理者・投稿ページのみ表示）
if st.session_state.is_admin:
    st.sidebar.markdown('**本文の文字装飾**')
    is_on_post = page == '投稿'
    is_bold = st.sidebar.checkbox('太字', disabled=not is_on_post)
    is_italic = st.sidebar.checkbox('イタリック', disabled=not is_on_post)
else:
    is_bold = False  # 未ログイン時は装飾なし
    is_italic = False

# 2-1) 投稿
if page == '投稿':
    st.title('投稿')

    col1, col2 = st.columns(2)
    with col1:
        if st.session_state.get('post_success'):
            st.success('投稿しました！')
            st.session_state.post_success = False
        st.subheader('記事を書く')
        title = st.text_input('タイトル')
        content = st.text_area('本文', height=150)
        #マークダウンの方法をメッセージに記載
        show_markdown_help()
        image = st.file_uploader('画像をアップロード', type=['png', 'jpg', 'jpeg'])

        if st.button('投稿する'):
            if title and content:
                styled = content
                if is_bold:
                    styled = f"**{styled}**" # 本文全体を太字に
                if is_italic:
                    styled = f"*{styled}*" # 本文全体をイタリックに
                post = {
                    'title': title,
                    'content': styled,
                    'image': encode_image(image) if image else None,
                    'created_at': datetime.now().strftime('%Y年%m月%d日')  # 追加
                }
                st.session_state.posts.append(post)
                save_posts(st.session_state.posts)
                st.session_state.post_success = True  # フラグを立てる
                st.rerun()  # 投稿後のフォームリセット
            else:
                st.error('タイトルと本文を入力してください')

    with col2:
        st.subheader('プレビュー')
        if title:
            st.markdown(f"### {title}")
        if content:
            preview = content
            if is_bold:
                preview = f"**{preview}**" # Markdownの太字
            if is_italic:
                preview = f"*{preview}*" # Markdownのイタリック
            st.markdown(preview.replace('\n', '  \n')) #改行を反映する
        if image:
            st.image(image, width=200) #プレビュー時の画像幅を200に固定

# 2-2) 記事一覧
elif page == '記事一覧':
    # バナー画像を表示（画像内にタイトルを含む想定）
    banner = load_banner_image()
    if banner:
        # メインコンテンツの左右余白をCSSで削ってバナーを広く表示
        banner_b64 = base64.b64encode(banner).decode('utf-8')
        st.markdown(f"""
            <style>
            .block-container {{
                padding-left: 3rem;
                padding-right: 1rem;
                max-width: 100%;
            }}
            </style>
            <img src="data:image/png;base64,{banner_b64}"
            style="width:100%; display:block; margin-bottom: 1rem;">
        """, unsafe_allow_html=True)
    else:
        # バナー画像がない場合は通常のタイトルを表示
        st.title('ktkt10のブログ')

    # 編集中の記事インデックスを管理
    if 'editing_index' not in st.session_state:
        st.session_state.editing_index = None

    if st.session_state.posts:
        for i, post in enumerate(reversed(st.session_state.posts)): # 新しい順に表示
            original_index = len(st.session_state.posts) - 1 - i

            # 編集フォーム（管理者かつ編集中の記事のみ表示）
            if st.session_state.is_admin and st.session_state.editing_index == original_index:
                # 装飾オプションはフォームの外に配置（フォーム内だと値がリセットされるため）
                edit_bold = st.checkbox('太字', key=f'edit_bold_{original_index}')
                edit_italic = st.checkbox('イタリック', key=f'edit_italic_{original_index}')

                with st.form(key=f'edit_form_{original_index}'):
                    new_title = st.text_input('タイトル', value=post['title'])
                    # 先頭・末尾の * をすべて除去して元のテキストを取り出す
                    raw_content = post['content'].strip('*')
                    new_content = st.text_area('本文', value=raw_content, height=150)
                    show_markdown_help()

                    # 画像編集エリア
                    st.markdown('**画像**')
                    if post.get('image'):
                        # 現在の画像を表示
                        current_image = base64.b64decode(post['image'])
                        st.image(current_image, width=200, caption='現在の画像')
                        delete_image = st.checkbox('この画像を削除する')
                    else:
                        delete_image = False
                    new_image = st.file_uploader('新しい画像をアップロード', type=['png', 'jpg', 'jpeg'])

                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        save_clicked = st.form_submit_button('変更を保存')
                    with col_cancel:
                        cancel_clicked = st.form_submit_button('キャンセル')

                    if save_clicked:
                        # 装飾オプションに応じてMarkdown記法を適用
                        styled = new_content
                        if edit_bold:
                            styled = f"**{styled}**"
                        if edit_italic:
                            styled = f"*{styled}*"
                        # 編集内容を上書き保存
                        st.session_state.posts[original_index]['title'] = new_title
                        st.session_state.posts[original_index]['content'] = styled
                        # 画像の更新処理
                        if new_image:
                            # 新しい画像がアップロードされた場合は差し替え
                            st.session_state.posts[original_index]['image'] = encode_image(new_image)
                        elif delete_image:
                            # 削除チェックが入っていた場合は画像を削除
                            st.session_state.posts[original_index]['image'] = None
                        # どちらもなければ画像はそのまま
                        save_posts(st.session_state.posts)
                        st.session_state.editing_index = None
                        st.rerun()
                    if cancel_clicked:
                        # 編集をキャンセルして通常表示に戻る
                        st.session_state.editing_index = None
                        st.rerun()
            else:
                st.subheader(post['title'])
                st.caption(post.get('created_at', '日付なし')) # 日付を追加
                st.markdown(post['content'].replace('\n', '  \n')) # 改行を反映する
                if post.get('image'):
                    image_data = base64.b64decode(post['image']) #Base64テキストを画像に戻す
                    st.image(image_data, width=400) # 画像幅を400pxに固定

                # 編集・削除ボタンは管理者のみ表示
                if st.session_state.is_admin:    
                    col_edit, col_delete, col_space = st.columns([1, 1, 8])
                    with col_edit:
                        if st.button('編集', key=f'edit_{original_index}'):
                            st.session_state.editing_index = original_index
                            st.rerun()
                    with col_delete:
                        if st.button('削除', key=f'delete_{original_index}'):
                            st.session_state.posts.pop(original_index)
                            save_posts(st.session_state.posts)
                            st.rerun()
                st.divider()  # 記事間の区切り線
    else:
        st.info('まだ記事がありません')

# 2-3) プロフィール
elif page == 'プロフィール':
    st.title('プロフィール')

    profile = st.session_state.profile

    # プレビュー（常に上に表示）
    saved_image = load_profile_image()
    if saved_image:
        st.image(saved_image, width=150)
    st.markdown(f"**名前：** {profile.get('name', '未設定')}")
    st.markdown(f"**自己紹介：** {profile.get('bio', '未設定')}")

    st.divider()

    # プロフィール編集は管理者のみ表示
    if st.session_state.is_admin:

        # 編集フォームの表示切り替え
        if 'show_profile_edit' not in st.session_state:
            st.session_state.show_profile_edit = False

        if st.button('プロフィールを編集'):
            st.session_state.show_profile_edit = not st.session_state.show_profile_edit

        if st.session_state.show_profile_edit:
            with st.form('profile_form'):
                name = st.text_input('名前', value=profile.get('name', ''))
                bio = st.text_area('自己紹介', value=profile.get('bio', ''))
                profile_image = st.file_uploader('アイコン画像', type=['png', 'jpg', 'jpeg'])
                submitted = st.form_submit_button('保存する')

                if submitted:
                    st.session_state.profile = {'name': name, 'bio': bio}
                    save_profile(st.session_state.profile)
                    if profile_image:
                        save_profile_image(profile_image)
                    st.session_state.show_profile_edit = False
                    st.rerun()