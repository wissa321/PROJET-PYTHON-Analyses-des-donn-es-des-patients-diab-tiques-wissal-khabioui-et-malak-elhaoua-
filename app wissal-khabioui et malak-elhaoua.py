import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder

st.set_page_config(page_title='Analyse des Patients Diabétiques', layout='wide')

st.title(' Analyse des données des patients diabétiques — Pima Indians Diabetes Dataset')

if 'df' not in st.session_state:
    st.session_state.df = None
    st.session_state.cleaned_df = None
    st.session_state.history = []

menu = st.sidebar.radio('Navigation', ['Accueil','Importation des données','Analyse exploratoire','Preprocessing','Visualisations','Exportation','À propos'])

if menu == 'Accueil':
    st.markdown('Application complète d’analyse, nettoyage, preprocessing et visualisation de données médicales.')

elif menu == 'Importation des données':
    file = st.file_uploader('Importer un fichier CSV', type=['csv'])
    if file:
        df = pd.read_csv(file)
        st.session_state.df = df.copy()
        st.session_state.cleaned_df = df.copy()
        st.success('Dataset chargé avec succès')
        st.dataframe(df.head())
        c1,c2,c3,c4=st.columns(4)
        c1.metric('Lignes',df.shape[0])
        c2.metric('Colonnes',df.shape[1])
        c3.metric('Doublons',df.duplicated().sum())
        c4.metric('Mémoire (KB)',round(df.memory_usage(deep=True).sum()/1024,2))
        st.write(df.dtypes)
        st.write(df.describe(include='all'))
        st.write(df.info())
        st.write('Colonnes numériques :', df.select_dtypes(include=np.number).columns.tolist())
        st.write('Colonnes catégorielles :', df.select_dtypes(exclude=np.number).columns.tolist())

elif menu == 'Analyse exploratoire':
    df = st.session_state.cleaned_df
    if df is not None:
        st.subheader('Statistiques')
        st.dataframe(df.describe(include='all'))
        st.subheader('Valeurs manquantes')
        missing = df.isnull().sum().reset_index()
        missing.columns=['Colonne','Valeurs manquantes']
        missing['%']=(missing['Valeurs manquantes']/len(df))*100
        st.dataframe(missing)
        st.subheader('Corrélations')
        num = df.select_dtypes(include=np.number)
        if not num.empty:
            fig = px.imshow(num.corr(), text_auto=True, color_continuous_scale='RdBu_r')
            st.plotly_chart(fig, use_container_width=True)
        st.subheader('Lignes dupliquées')
        st.dataframe(df[df.duplicated()])
    else:
        st.warning('Importer un fichier d’abord')

elif menu == 'Preprocessing':
    df = st.session_state.cleaned_df
    if df is not None:
        option = st.selectbox('Valeurs manquantes', ['Aucune','Supprimer lignes','Supprimer colonnes','Remplacer par moyenne','Remplacer par médiane','Remplacer par mode','Valeur personnalisée'])
        if st.button('Appliquer'):
            if option == 'Supprimer lignes':
                df=df.dropna()
            elif option == 'Supprimer colonnes':
                df=df.dropna(axis=1)
            elif option == 'Remplacer par moyenne':
                df=df.fillna(df.mean(numeric_only=True))
            elif option == 'Remplacer par médiane':
                df=df.fillna(df.median(numeric_only=True))
            elif option == 'Remplacer par mode':
                df=df.fillna(df.mode().iloc[0])
            st.session_state.cleaned_df=df
            st.success('Traitement appliqué')

        if st.button('Supprimer doublons'):
            st.session_state.cleaned_df = df.drop_duplicates()
            st.success('Doublons supprimés')

        num_cols = df.select_dtypes(include=np.number).columns.tolist()
        if num_cols:
            col = st.selectbox('Colonne numérique', num_cols)
            transform = st.selectbox('Transformation', ['Normalisation','Standardisation'])
            if st.button('Transformer'):
                if transform == 'Normalisation':
                    scaler = MinMaxScaler()
                else:
                    scaler = StandardScaler()
                df[col] = scaler.fit_transform(df[[col]])
                st.session_state.cleaned_df = df
                st.success('Transformation appliquée')

        drop_cols = st.multiselect('Supprimer colonnes', df.columns)
        if st.button('Supprimer colonnes sélectionnées'):
            st.session_state.cleaned_df=df.drop(columns=drop_cols)
            st.success('Colonnes supprimées')

elif menu == 'Visualisations':
    df = st.session_state.cleaned_df
    if df is not None:
        cols = df.columns.tolist()
        chart = st.selectbox('Type graphique',['Histogramme','Boxplot','Scatter','Bar','Pie'])
        x = st.selectbox('X', cols)
        y = st.selectbox('Y', cols)
        color = st.color_picker('Couleur', '#1f77b4')
        fig = None
        if chart == 'Histogramme':
            fig = px.histogram(df, x=x, color_discrete_sequence=[color])
        elif chart == 'Boxplot':
            fig = px.box(df, y=y, color_discrete_sequence=[color])
        elif chart == 'Scatter':
            fig = px.scatter(df, x=x, y=y, color_discrete_sequence=[color])
        elif chart == 'Bar':
            fig = px.bar(df, x=x, y=y, color_discrete_sequence=[color])
        elif chart == 'Pie':
            fig = px.pie(df, names=x)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
            img = BytesIO()
            fig.write_image(img, format='png')
            st.download_button('Télécharger PNG', img.getvalue(), 'graphique.png')

elif menu == 'Exportation':
    df = st.session_state.cleaned_df
    if df is not None:
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button('Télécharger CSV', csv, 'dataset_nettoye.csv')
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer,index=False)
        st.download_button('Télécharger Excel', buffer.getvalue(), 'dataset_nettoye.xlsx')
        stats = df.describe(include='all').to_csv().encode('utf-8')
        st.download_button('Télécharger statistiques', stats, 'statistiques.csv')

else:
    st.markdown('Projet réalisé en Python avec Streamlit, Pandas, NumPy, Matplotlib, Plotly et OpenPyXL conformément au cahier des charges.')



            

        



