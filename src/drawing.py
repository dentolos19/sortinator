import pygame

import colors


class Drawing:
    PADDING = 50  # padding from one horizontal side of the window in pixels
    TOP_PADDING = 100  # padding from the top of the window in pixels

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.font = pygame.font.SysFont(None, 32)
        self.window = pygame.display.set_mode((self.width, self.height))

    def set_list(self, values):
        self.list = values
        self.minimum_value = min(values, default=0)
        maximum_value = max(values, default=0)
        self.block_width = max(
            (self.width - (self.PADDING * 2)) / max(len(values), 1), 1
        )
        self.block_height = (self.height - self.TOP_PADDING) / (
            maximum_value - self.minimum_value + 1
        )

    def draw_text(self, text):
        rendered_text = self.font.render(text, True, colors.BLACK)
        self.window.blit(
            rendered_text,
            ((self.width / 2) - (rendered_text.get_width() / 2), 20),
        )

    def draw_list(self, color_blocks=None):
        if color_blocks is None:
            color_blocks = {}

        for index, value in enumerate(self.list):
            normalized_value = value - self.minimum_value + 1

            # calculate the x and y coordinates of the block
            x = self.PADDING + (index * self.block_width)
            y = self.height - (normalized_value * self.block_height)

            # calculate the width and height of the block
            width = self.block_width
            height = normalized_value * self.block_height

            # set the default color to black
            color = colors.BLACK

            # check if the current index is in the dictionary
            if index in color_blocks:
                # if it is, set the color to the corresponding value in the dictionary
                color = color_blocks[index]

            # draw the block on the window
            pygame.draw.rect(self.window, color, (x, y, width, height))
