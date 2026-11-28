# 0001. pygame-ce for Rendering

- Status: Accepted
- Date: 2026-11-28

## Context

Sortinator is a small desktop visualizer that redraws a list of bars every frame and reacts to key presses. The standard stack covers web applications with TypeScript and Python services, but has no choice for a desktop graphics window.

## Decision

Use [pygame-ce](https://pyga.me) for the window, input, and drawing, managed with uv like any other Python project. A web front end with TanStack Start and React was the convention's alternative, and upstream pygame was the closest library alternative; pygame-ce was kept because the project already used it and its simple frame loop suits a step-by-step animation.

## Consequences

- The app runs locally as a desktop window and needs a display; it is not deployed anywhere.
- There is no widget toolkit, so any new UI, such as buttons or sliders, has to be drawn by hand or needs a new decision.
