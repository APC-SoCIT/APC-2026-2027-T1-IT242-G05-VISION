# Files and Next Steps
The issue with the current repository is that there are several files scattered around the system. The goal of this file is to create a preliminary draft on how the system must be setup and structured.

# system/
The below files are located directly inside the `system/` directory.

**setup.sh**
> `setup.sh` is the first file to be ran after cloning the repository into a machine. It downloads dependencies, including updating the machine's OS (a Ubuntu 24.04 LTS), MariaDB, NVM, Node, Yarn, UV, Python 3.12, and Frappe Framework v15. The directories within `system/`, `frontend/` and `backend/`, are populated with the needed data through `yarn install` and `bench init`.

**frappe_setup.sh**
> `frappe_setup.sh` is the next file to be ran. It is primarily concerned with creating the Frappe app and the site it will reside in. At the moment, it only creates the modules inside the app, `vision-system`, and populates it with its DocTypes before installing the app onto the site.

### The Next Steps in `system/`
Currently the system in `mcsproj-dev-branch-ashlee` relies on the `patches/` folder to enact changes in the design and to finish setup. Instead, `frappe_setup.sh` must be expanded to do the setup in the following order:

1. Create the site and setup the Administrator account.
2. Create the roles (CBO, CFO, COO, CTO).
2. Create the app, then create the modules by copying over `modules.txt`, in `system/backend/copies/`, then the module contents, before installing the app into the site.

The users are created not by a script but by utilizing the provided Frappe Desk UI to create and assign roles.