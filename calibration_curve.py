def plot_calibration_curve(df, score, target, groupby = [], n=20):
    def _calibration_curve(target, score):
        breakpoints = list(np.unique(score.quantile(q=[q/n for q in range(0, n+1)]).values))
        return (
            pd.DataFrame({'target': target, 'grupo': pd.cut(score, bins=breakpoints, include_lowest=True, right=True, labels=list(range(len(breakpoints)-1))), 'score': score})
            .groupby('grupo')
            .agg(**{
                'Probabilidade Média Prevista': ('score', 'mean'),
                'Frequência Verdadeira' : ('target', 'mean'),
                'Porcentagem': ('target', 'count'),
                'Min Score': ('score', 'min'),
                'Max Score': ('score', 'max')})
            .reset_index(drop=True)
            .assign(Porcentagem = lambda df: df['Porcentagem'] / (df['Porcentagem'].sum()))
        )
        
    if groupby:
        groupby_values = df[groupby].unique()
        _df = pd.DataFrame()
        for groupby_value in groupby_values:
            _df = pd.concat([_df,_calibration_curve(
                df.loc[lambda df: df[groupby] == groupby_value, target],
                df.loc[lambda df: df[groupby] == groupby_value, score]).assign(**{groupby: groupby_value})])
            px_line_args = {'color': groupby}
    else:
        _df = _calibration_curve(df[target], df[score])
        px_line_args = {}
        
    # 2. Cria o gráfico de dispersão (os pontos de calibração)
    fig = px.line(
        _df,
        x='Probabilidade Média Prevista',
        y='Frequência Verdadeira',
        hover_data=['Porcentagem', 'Min Score', 'Max Score'],
        markers=True, # Adiciona os pontos
        **px_line_args
    )

    # 3. Adiciona a linha de calibração perfeita (diagonal y=x)
    # Uma calibração perfeita é quando prob_true = prob_pred
    fig.add_shape(
        type="line",
        x0=0, y0=0, x1=1, y1=1,
        line=dict(color="Red", width=1, dash="dash"),
        name='Perfeita Calibração'
    )

    # 4. Ajustes estéticos
    fig.update_layout(
        width=1000,   
        height=1000,
        yaxis_range=[0, 1], # Garante que os eixos vão de 0 a 1
        xaxis_range=[0, 1]
    )

    display(_df)
    
    fig.show()