#include <iostream>
#include <cstring>
using namespace std;

class Employe{
    int code;
    char *nom;
    float salaire;
public:
    Employe(){
        code = 0;
        nom = new char[1];
        strcpy(nom, "\0");
        salaire = 0;
    }
    Employe(int c, char *n, float s)
    {
        code = c;
        nom = new char[strlen(n) + 1];
        nom = strcpy(nom, n);
        salaire = s;
    }
    Employe(Employe& e){
        code = e.code;
        nom = new char[strlen(e.nom) + 1];
        nom = strcpy(nom , e.nom);
        salaire = e.salaire;
    }
    ~Employe(){
        delete[] nom;
    }
    void afficher(){
        cout << "code :" << code << endl;
        cout << "nom :" << nom << endl; 
        cout << "salaire :" << salaire << endl; 
    }
    float calculer_salaire(){
        return salaire;
    }
    bool operator<(Employe &e){
        return this->salaire < e.salaire;
    }
    bool operator>(Employe &e){
        return this->salaire > e.salaire;
    }
    Employe
};

int main()
{
    return 0;
}