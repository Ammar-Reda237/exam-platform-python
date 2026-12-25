class Navigator:
    """يتحكم في التنقل بين الصفحات ويحمل current_user وservices."""

    def __init__(self, root, services):
        self.root = root
        self.services = services
        self.pages = {}
        self.roles = {}
        self.current_page = None
        self.current_user = None

    def register(self, name, builder, roles=None):
        self.pages[name] = builder
        self.roles[name] = roles

    def show(self, name, **kwargs):
        allowed = self.roles.get(name)
        if allowed is not None:
            role = self.current_user["role"] if self.current_user else None
            if role not in allowed:
                name, kwargs = "login", {}

        if self.current_page is not None:
            self.current_page.destroy()

        page = self.pages[name](self.root, self, **kwargs)
        if getattr(page, "fullscreen", False):
            page.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            page.place(relx=0.5, rely=0.5, anchor="center")
        self.current_page = page
