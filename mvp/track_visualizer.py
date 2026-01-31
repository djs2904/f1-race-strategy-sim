import fastf1
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import os

# Setup FastF1 Cache
CACHE_DIR = 'f1_cache'
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

fastf1.Cache.enable_cache(CACHE_DIR)

class TrackVisualizer:
    """
    Beautiful, Streamlit-native track visualizer.
    Matches Streamlit's design language perfectly.
    """
    
    def __init__(self):
        # Detect Streamlit theme
        self.is_dark_theme = self._detect_streamlit_theme()
    
    @staticmethod
    def _detect_streamlit_theme():
        """Detect if Streamlit is using dark theme."""
        try:
            # Try to get theme from Streamlit config
            import streamlit as st
            theme = st.get_option("theme.base")
            return theme == "dark"
        except:
            # Default to light
            return False

    @staticmethod
    def rotate(xy, angle):
        """Rotate coordinates by angle (radians)."""
        rot_mat = np.array([
            [np.cos(angle), np.sin(angle)],
            [-np.sin(angle), np.cos(angle)]
        ])
        return np.matmul(xy, rot_mat)

    @st.cache_data(show_spinner=False, ttl=3600)
    def _fetch_session_data(_self, circuit_name, year):
        """Fetch session data with caching."""
        try:
            session = fastf1.get_session(year, circuit_name, 'R')
            session.load(laps=True, telemetry=True, weather=False, messages=False)
            return session
        except:
            try:
                session = fastf1.get_session(year, circuit_name, 'Q')
                session.load(laps=True, telemetry=True, weather=False, messages=False)
                return session
            except:
                return None

    def _get_streamlit_colors(self):
        """Get colors that match Streamlit's theme."""
        # Streamlit's color palette
        colors = {
            'light': {
                'background': '#FFFFFF',
                'secondary_bg': '#F0F2F6',
                'track': '#31333F',
                'track_fill': '#262730',
                'racing_line': '#FF4B4B',  # Streamlit red
                'corner_bg': '#F0F2F6',
                'corner_border': '#BFBFBF',
                'corner_text': '#31333F',
                'text': '#31333F',
                'grid': '#E6E6E6'
            },
            'dark': {
                'background': '#0E1117',
                'secondary_bg': '#262730',
                'track': '#FAFAFA',
                'track_fill': '#262730',
                'racing_line': '#FF4B4B',  # Streamlit red
                'corner_bg': '#262730',
                'corner_border': '#4A4A4A',
                'corner_text': '#FAFAFA',
                'text': '#FAFAFA',
                'grid': '#1E1E1E'
            }
        }
        
        theme = 'dark' if self.is_dark_theme else 'light'
        return colors[theme]

    def create_track_visualization(self, circuit_name, year=2024, show_corners=True):
        """
        Creates a beautiful track visualization matching Streamlit's design.
        
        Args:
            circuit_name: Name of the circuit
            year: Season year
            show_corners: Whether to show corner numbers
        """
        session = self._fetch_session_data(circuit_name, year)
        
        if session is None:
            return self._create_error_plot(circuit_name, year)

        try:
            # Extract track data
            lap = session.laps.pick_fastest()
            if lap is None:
                return self._create_error_plot(circuit_name, year, "No lap data available")

            pos = lap.get_pos_data()
            circuit_info = session.get_circuit_info()
            
            track = pos.loc[:, ('X', 'Y')].to_numpy()
            track_angle = circuit_info.rotation / 180 * np.pi
            rotated_track = self.rotate(track, angle=track_angle)
            
            # Get Streamlit-matching colors
            colors = self._get_streamlit_colors()
            
            fig = go.Figure()
            
            # Track base (filled area with shadow effect)
            fig.add_trace(go.Scatter(
                x=rotated_track[:, 0],
                y=rotated_track[:, 1],
                mode='lines',
                line=dict(color=colors['track_fill'], width=22),
                fill='toself',
                fillcolor=colors['track_fill'],
                hoverinfo='skip',
                showlegend=False,
                opacity=0.95
            ))
            
            # Track border (for definition)
            fig.add_trace(go.Scatter(
                x=rotated_track[:, 0],
                y=rotated_track[:, 1],
                mode='lines',
                line=dict(color=colors['track'], width=1, dash='solid'),
                hoverinfo='skip',
                showlegend=False,
                opacity=0.3
            ))
            
            # Racing line (Streamlit signature red)
            fig.add_trace(go.Scatter(
                x=rotated_track[:, 0],
                y=rotated_track[:, 1],
                mode='lines',
                line=dict(color=colors['racing_line'], width=1.5, dash='dot'),
                hoverinfo='skip',
                showlegend=False,
                opacity=0.7
            ))
            
            # Corner markers (Streamlit style)
            if show_corners and circuit_info is not None and hasattr(circuit_info, 'corners'):
                offset_vector = [380, 0]
                
                for _, corner in circuit_info.corners.iterrows():
                    txt = f"{corner['Number']}"
                    
                    offset_angle = corner['Angle'] / 180 * np.pi
                    offset_x, offset_y = self.rotate(offset_vector, angle=offset_angle)
                    
                    text_x = corner['X'] + offset_x
                    text_y = corner['Y'] + offset_y
                    text_x, text_y = self.rotate([text_x, text_y], angle=track_angle)
                    
                    # Streamlit-style corner markers
                    fig.add_trace(go.Scatter(
                        x=[text_x],
                        y=[text_y],
                        mode='markers+text',
                        marker=dict(
                            size=22,
                            color=colors['corner_bg'],
                            line=dict(color=colors['corner_border'], width=1),
                            opacity=0.9
                        ),
                        text=[txt],
                        textposition="middle center",
                        textfont=dict(
                            color=colors['corner_text'],
                            size=9,
                            family="sans-serif",
                            weight=500
                        ),
                        hovertemplate=f'<b>Turn {txt}</b><extra></extra>',
                        showlegend=False
                    ))

            # Start/Finish marker (clean and modern)
            fig.add_trace(go.Scatter(
                x=[rotated_track[0, 0]],
                y=[rotated_track[0, 1]],
                mode='markers+text',
                marker=dict(
                    size=14,
                    color=colors['racing_line'],
                    symbol='diamond',
                    line=dict(color=colors['background'], width=2)
                ),
                text=['START'],
                textposition='top center',
                textfont=dict(
                    color=colors['racing_line'],
                    size=8,
                    family='sans-serif',
                    weight=600
                ),
                hovertemplate='<b>Start/Finish Line</b><extra></extra>',
                showlegend=False
            ))

            # Streamlit-style layout
            fig.update_layout(
                title=dict(
                    text=f"<b>{session.event['EventName']}</b>",
                    font=dict(
                        size=18,
                        color=colors['text'],
                        family="sans-serif"
                    ),
                    x=0.5,
                    xanchor='center',
                    y=0.97,
                    yanchor='top'
                ),
                plot_bgcolor=colors['background'],
                paper_bgcolor=colors['background'],
                xaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    showticklabels=False,
                    scaleanchor='y',
                    scaleratio=1
                ),
                yaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    showticklabels=False
                ),
                showlegend=False,
                margin=dict(l=15, r=15, t=50, b=15),
                height=420,
                hovermode='closest',
                hoverlabel=dict(
                    bgcolor=colors['secondary_bg'],
                    font=dict(
                        family="sans-serif",
                        size=12,
                        color=colors['text']
                    ),
                    bordercolor=colors['corner_border']
                )
            )
            
            return fig

        except Exception as e:
            return self._create_error_plot(circuit_name, year, str(e)[:50])

    def create_mini_track_preview(self, circuit_name, year=2024, height=160):
        """
        Minimal track preview matching Streamlit's sidebar aesthetic.
        """
        session = self._fetch_session_data(circuit_name, year)
        
        if session is None:
            return self._create_error_plot(circuit_name, year, height=height)
        
        try:
            lap = session.laps.pick_fastest()
            if lap is None:
                return self._create_error_plot(circuit_name, year, height=height)
            
            pos = lap.get_pos_data()
            circuit_info = session.get_circuit_info()
            
            track = pos.loc[:, ('X', 'Y')].to_numpy()
            track_angle = circuit_info.rotation / 180 * np.pi
            rotated_track = self.rotate(track, angle=track_angle)
            
            colors = self._get_streamlit_colors()
            
            fig = go.Figure()
            
            # Track
            fig.add_trace(go.Scatter(
                x=rotated_track[:, 0],
                y=rotated_track[:, 1],
                mode='lines',
                line=dict(color=colors['track_fill'], width=14),
                fill='toself',
                fillcolor=colors['track_fill'],
                hoverinfo='skip',
                showlegend=False,
                opacity=0.9
            ))
            
            # Racing line
            fig.add_trace(go.Scatter(
                x=rotated_track[:, 0],
                y=rotated_track[:, 1],
                mode='lines',
                line=dict(color=colors['racing_line'], width=1, dash='dot'),
                hoverinfo='skip',
                showlegend=False,
                opacity=0.6
            ))
            
            # Start
            fig.add_trace(go.Scatter(
                x=[rotated_track[0, 0]],
                y=[rotated_track[0, 1]],
                mode='markers',
                marker=dict(
                    size=7,
                    color=colors['racing_line'],
                    symbol='diamond'
                ),
                hoverinfo='skip',
                showlegend=False
            ))
            
            fig.update_layout(
                xaxis=dict(
                    showgrid=False,
                    showticklabels=False,
                    zeroline=False,
                    scaleanchor='y',
                    scaleratio=1
                ),
                yaxis=dict(
                    showgrid=False,
                    showticklabels=False,
                    zeroline=False
                ),
                plot_bgcolor=colors['background'],
                paper_bgcolor=colors['background'],
                height=height,
                margin=dict(l=3, r=3, t=3, b=3),
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            return self._create_error_plot(circuit_name, year, height=height)

    def _create_error_plot(self, circuit_name, year, error_msg="Data unavailable", height=420):
        """Clean error message matching Streamlit style."""
        colors = self._get_streamlit_colors()
        
        fig = go.Figure()
        
        fig.add_annotation(
            text=f"<b>Track data unavailable</b><br>"
                 f"<span style='font-size:11px; opacity:0.7;'>{circuit_name} ({year})</span><br>"
                 f"<span style='font-size:9px; opacity:0.5;'>{error_msg}</span>",
            showarrow=False,
            font=dict(size=13, color=colors['text'], family="sans-serif"),
            align="center"
        )
        
        fig.update_layout(
            plot_bgcolor=colors['background'],
            paper_bgcolor=colors['background'],
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            height=height,
            margin=dict(l=15, r=15, t=15, b=15)
        )
        
        return fig


if __name__ == "__main__":
    print("Testing Streamlit-Native Track Visualizer...")
    viz = TrackVisualizer()
    
    print("\n1. Testing full visualization...")
    fig = viz.create_track_visualization("Silverstone", 2024, show_corners=True)
    fig.show()
    
    print("\n2. Testing mini preview...")
    mini = viz.create_mini_track_preview("Monaco", 2024)
    mini.show()
    
    print("\nTest complete! Track maps match Streamlit's aesthetic.")