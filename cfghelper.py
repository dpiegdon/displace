class DesktopSetup:
    """ Datastructure defining screen setups for a whole desktop """
    def __init__(self, *outputs, postexec=None):
        self.__outputs = outputs
        self.__postexec = postexec if postexec else []

    @property
    def outputs(self):
        """ returns all outputs """
        return self.__outputs

    def output(self, name):
        """ returns specified output """
        for outp in self.__outputs:
            if outp.name == name:
                return outp
        raise ValueError(f"Unknown output '{name}'")

    @property
    def postexec(self):
        """ returns all registered postexecs """
        return self.__postexec

    def __str__(self):
        setup = ("<DesktopSetup outputs:\n\t"
                 + "\n\t".join((f"{outp}" for outp in self.outputs)))
        if self.postexec:
            setup += ("\n     postexec:\n\t"
                      + "\n\t".join(self.postexec))

        setup += "\n     >"
        return setup


class OutputSetup():
    __valid_rotations = {"normal", "left", "right", "inverted"}
    __valid_directions = ("above", "right-of", "left-of", "below")
    __valid_modes = ("max_area", "max_width")
    """ Datastructure defining setup of a single output == display """
    def __init__(self, name, scale=None, location=None, rotation=None,
                 primary=None, mode=None):
        self.__name = name

        self.__scale = (1, 1) if scale is None else scale
        if not isinstance(self.__scale, tuple):
            raise ValueError("scale must be None or a tuple of two ints")

        self.__location = (0, 0) if location is None else location
        if not (self.__is_pair(self.__location, int)
                or (self.__is_pair(self.__location, str)
                    and self.__location[0] in self.__valid_directions)):
            raise ValueError("location must be None, a tuple of two ints "
                             + "or a tuple (direction, port) with direction "
                             + f"one of {self.__valid_directions}, "
                             + f"not {location!r}")

        self.__rotation = "normal" if rotation is None else rotation
        if self.__rotation not in self.__valid_rotations:
            raise ValueError("rotation must be None or one of "
                             + f"{self.__valid_rotations}.")

        self.__primary = False if primary is None else primary
        if self.__primary not in {True, False}:
            raise ValueError("primary must be None or a boolean value")

        self.__mode = "max_area" if mode is None else mode
        if not (self.__is_pair(self.__mode, int)
                or (isinstance(self.__mode, str)
                    and self.__mode in self.__valid_modes)):
            raise ValueError("mode must be None, a tuple of two ints "
                             + f"or one of {self.__valid_modes}, "
                             + f"not {mode!r}")

        #   location: any of:
        #           tuple (x,y)               e.g. (0, 0)
        #           tuple (direction, port)   e.g. ("left-of", "Text:BenQ_LCD")
        #                       direction can be any of "above",
        #                       "right-of", "left-of", "below".
        #                       port can be a port-name or a
        #                       display name, or "previous".
        #   mode: any of:
        #           tuple (width, height)
        #           str "max_area" or "max_width"
        #   primary: bool
        #   rotate: str (one of "normal", "left", "right", "inverted")
        #   scale: tuple (width-scale, height-scale)
        # FIXME:
        # location=(x,y) or (direction,port,align)
        # FIXME: make explicit params with sane defaults?

    @staticmethod
    def __is_pair(value, kind):
        """ is value a tuple of two elements of given type? """
        return (isinstance(value, tuple) and len(value) == 2
                and all(isinstance(v, kind) for v in value))

    @property
    def name(self):
        """Identifying name/string of output."""
        return self.__name

    @property
    def scale(self):
        """ return scale property """
        return self.__scale

    @property
    def rotation(self):
        """ return rotation property """
        return self.__rotation

    @property
    def location(self):
        """ return location property """
        return self.__location

    @property
    def primary(self):
        """ return primary property """
        return self.__primary

    @property
    def mode(self):
        """ return mode property """
        return self.__mode

    def __str__(self):
        outp = f"<Output '{self.name}'"
        if self.__scale is not None:
            outp += f" scale='{self.__scale}'"
        if self.__rotation is not None:
            outp += f" rotation='{self.__rotation}'"
        if self.__location is not None:
            outp += f" location='{self.__location}'"
        if self.__primary is not None:
            outp += f" primary='{self.__primary}'"
        if self.__mode is not None:
            outp += f" mode='{self.__mode}'"
        outp += ">"
        return outp


def xinput_set(device, prop, value, *extraargs):
    """ postexec manipulation of input device properties """
    args = " ".join(extraargs)
    return f"xinput {args} set-prop '{device}' '{prop}' {value}"


def xinput_map(device, screen):
    """ postexec map input device to output screen """
    return f"xinput --map-to-output '{device}' '{screen}'"


def xinput_enable(device, enable=True):
    """ postexec en- or disabling of input device properties """
    return xinput_set(device, "Device Enabled", 1 if enable else 0)
